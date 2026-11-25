"""Event builder and events.jsonl (Phase 2, P2.5)."""

from __future__ import annotations

import json

from packagescope.models import Event
from packagescope.trace import events as ev
from packagescope.trace import parser
from packagescope.trace.normalize import Normalizer

START = (
    '31 1795584611.900 openat(AT_FDCWD</p>, "/home/sandbox/.ssh/id_rsa", O_RDONLY <unfinished ...>'
)
OTHER = '32 1795584611.901 openat(AT_FDCWD</p>, "/etc/hosts", O_RDONLY) = 5</etc/hosts>'
RESUMED = "31 1795584611.950 <... openat resumed>) = -1 ENOENT (No such file or directory)"
LINES = [
    '31 1795584611.800 execve("/usr/local/sbin/node", ["node", "x.js"], 0x1 /* 9 vars */) '
    "= -1 ENOENT (No such file or directory)",
    '31 1795584611.810 execve("/usr/local/bin/node", ["node", "x.js"], 0x1 /* 9 vars */) = 0',
    START,
    OTHER,
    RESUMED,
    '31 1795584611.960 openat(AT_FDCWD</sandbox/project/node_modules/x>, "lib/../.env", '
    "O_RDONLY) = 6</sandbox/project/node_modules/x/.env>",
    '31 1795584611.970 openat(AT_FDCWD, "/tmp//out.txt", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 7',
    '31 1795584611.975 openat(AT_FDCWD, "/tmp/log", O_WRONLY|O_APPEND) = 8',
    "31 1795584611.980 connect(9<TCP:[1]>, {sa_family=AF_INET, sin_port=htons(8080), "
    'sin_addr=inet_addr("172.22.0.2")}, 16) = -1 EINPROGRESS (Operation now in progress)',
    '31 1795584611.981 connect(9<UNIX-STREAM:[2]>, {sa_family=AF_UNIX, sun_path="/x"}, 110) = 0',
    '31 1795584611.990 sendto(10<UDP:[3]>, "abc", 3, 0, {sa_family=AF_INET, sin_port=htons(53), '
    'sin_addr=inet_addr("127.0.0.11")}, 16) = 3',
]


def build(phase_start: float | None = 1795584611.700) -> list[Event]:
    records = parser.parse_lines(LINES).records
    normalizer = Normalizer({"127.0.0.11:53": "dns-resolver:53"}, collector_ip="172.22.0.2")
    return ev.build_events(
        records,
        phase="install",
        evidence_file="raw/install.trace",
        phase_start=phase_start,
        normalizer=normalizer,
    )


def by_target(events: list[Event], target: str) -> Event:
    return next(e for e in events if e.target == target)


def test_evidence_for_normal_and_resumed_calls():
    """T-P2-08"""
    events = build()
    hosts = by_target(events, "/etc/hosts")
    assert hosts.evidence.to_dict() == {"file": "raw/install.trace", "line": 4, "raw": OTHER}
    key = by_target(events, "/home/sandbox/.ssh/id_rsa")
    assert key.evidence.file == "raw/install.trace"
    assert key.evidence.line == 3
    assert key.evidence.raw == START + " ... " + RESUMED
    assert key.success is False
    assert key.errno == "ENOENT"
    assert key.ts == 1795584611.900


def test_ids_categories_actions_and_relative_time():
    """T-P2-08"""
    events = build()
    assert [e.id for e in events] == [f"install-{n:06d}" for n in range(1, len(events) + 1)]
    summary = [(e.category, e.action, e.target) for e in events]
    assert summary == [
        ("process", "exec", "/usr/local/sbin/node"),
        ("process", "exec", "/usr/local/bin/node"),
        ("file", "read", "/home/sandbox/.ssh/id_rsa"),
        ("file", "read", "/etc/hosts"),
        ("file", "read", "/sandbox/project/node_modules/x/.env"),
        ("file", "create", "/tmp/out.txt"),
        ("file", "write", "/tmp/log"),
        ("network", "connect", "collector:8080"),
        ("network", "send", "dns-resolver:53"),
    ]
    assert events[0].t_rel_s == 0.1
    assert events[2].signature == "file:read:/home/sandbox/.ssh/id_rsa"


def test_relative_path_resolved_against_cwd_annotation():
    """T-P2-08"""
    env_file = by_target(build(), "/sandbox/project/node_modules/x/.env")
    assert env_file.details == {
        "cwd": "/sandbox/project/node_modules/x",
        "flags": ["O_RDONLY"],
        "relative": True,
        "requested": "lib/../.env",
    }
    assert env_file.process.argv == ["node", "x.js"]


def test_network_details_and_outcomes():
    """T-P2-08"""
    events = build()
    collector = by_target(events, "collector:8080")
    assert collector.details == {
        "address": "172.22.0.2",
        "family": "AF_INET",
        "outcome": "in_progress",
        "port": 8080,
        "protocol": "tcp",
    }
    assert collector.success is False
    dns = by_target(events, "dns-resolver:53")
    assert dns.details["outcome"] == "sent"
    assert dns.details["protocol"] == "udp"
    assert dns.success is True
    assert not any(e.target.startswith("/x") for e in events if e.category == "network")


def test_failed_execve_during_path_search_is_not_success():
    """T-P2-13"""
    events = build()
    failed, ok = events[0], events[1]
    assert failed.success is False
    assert failed.errno == "ENOENT"
    assert failed.retval == "-1"
    assert ok.success is True
    assert ok.details == {"argv": ["node", "x.js"], "envp_count": 9}


def test_relative_time_falls_back_to_first_trace_timestamp():
    """T-P2-08"""
    events = build(phase_start=None)
    assert events[0].t_rel_s == 0.0
    assert events[1].t_rel_s == 0.01


def test_events_jsonl_round_trip_is_lossless(tmp_path):
    """T-P2-12"""
    events = build()
    path = tmp_path / "events.jsonl"
    ev.write_events(path, events)
    raw = path.read_bytes()
    assert b"\r" not in raw
    assert len(raw.splitlines()) == len(events)
    loaded = ev.read_events(path)
    assert loaded == events
    assert [e.to_dict() for e in loaded] == [json.loads(line) for line in raw.splitlines()]


def test_net_outcome_without_errno():
    """T-P2-08"""
    (record,) = parser.parse_lines(
        [
            '1 1.0 connect(3, {sa_family=AF_INET, sin_port=htons(1), sin_addr=inet_addr("1.2.3.4")}'
            ", 16 <unfinished ...>"
        ]
    ).records
    assert ev.net_outcome(record) == "failed:unknown"


def test_read_phase_marks_skips_garbage(tmp_path):
    """T-P2-08"""
    log = tmp_path / "phases.log"
    log.write_text(
        "harness_start 100.5\ninstall_start 101.25\nuse_skipped_no_usage_script\nbad x\n",
        encoding="utf-8",
    )
    assert ev.read_phase_marks(log) == {"harness_start": 100.5, "install_start": 101.25}
    assert ev.read_phase_marks(tmp_path / "missing.log") == {}


def test_analyze_run_writes_events_and_parse_stats(tmp_path):
    """T-P2-12"""
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "install.trace").write_text("\n".join(LINES) + "\n19 1.0 garbage(\n", encoding="utf-8")
    (raw / "phases.log").write_text("install_start 1795584611.700\n", encoding="utf-8")
    manifest = {
        "run_id": "RUN1",
        "canary": "PSCANARY-RUN1-x",
        "network": {"collector_ip": "172.22.0.2"},
    }
    analysis = ev.analyze_run(tmp_path, manifest, {"127.0.0.11:53": "dns-resolver:53"})
    assert analysis.traces_present == {"install": True, "use": False}
    assert analysis.stats["install"].unparsed == 1
    assert analysis.counts() == {"install": {"file": 5, "network": 2, "process": 2}}
    ev.write_analysis(tmp_path, analysis)
    stats = json.loads((tmp_path / "parse_stats.json").read_text(encoding="utf-8"))
    assert stats["phases"]["install"]["unparsed"] == 1
    assert len(ev.read_events(tmp_path / "events.jsonl")) == 9
