"""Security rules PS-R1..PS-R5, deduplication and finding IDs (Phase 3, P3.6)."""

from __future__ import annotations

from packagescope.analysis.delivery import DeliveryResult
from packagescope.analysis.policy import load_policy
from packagescope.analysis.rules import MAX_EVIDENCE, evaluate
from packagescope.models import Event
from packagescope.trace import events as ev
from packagescope.trace import parser
from packagescope.trace.normalize import Normalizer

POLICY = load_policy()
T0 = 1795584611.0
NO_DELIVERY = DeliveryResult(available=True)


def events_from(lines: list[str], phase: str = "install") -> list[Event]:
    records = parser.parse_lines(lines).records
    return ev.build_events(
        records,
        phase=phase,
        evidence_file=f"raw/{phase}.trace",
        phase_start=T0,
        normalizer=Normalizer({"127.0.0.11:53": "dns-resolver:53"}, collector_ip="172.22.0.2"),
    )


def openat(pid: int, t: float, path: str, ok: bool = True, flags: str = "O_RDONLY") -> str:
    ret = f"5<{path}>" if ok else "-1 ENOENT (No such file or directory)"
    return f'{pid} {T0 + t:.6f} openat(AT_FDCWD, "{path}", {flags}) = {ret}'


def execve(pid: int, t: float, exe: str, ok: bool = True) -> str:
    ret = "0" if ok else "-1 ENOENT (No such file or directory)"
    name = exe.rsplit("/", 1)[-1]
    return f'{pid} {T0 + t:.6f} execve("{exe}", ["{name}", "-a"], 0x1 /* 9 vars */) = {ret}'


def connect(pid: int, t: float, ip: str, port: int, ret: str) -> str:
    return (
        f"{pid} {T0 + t:.6f} connect(9<TCP:[1]>, {{sa_family=AF_INET, sin_port=htons({port}), "
        f'sin_addr=inet_addr("{ip}")}}, 16) = {ret}'
    )


def run(lines: list[str], phase: str = "install"):
    return evaluate(events_from(lines, phase), POLICY, NO_DELIVERY, {phase: T0})


def targets(result, rule_id: str) -> set[str]:
    return {f.target for f in result.findings if f.rule_id == rule_id}


def test_r1_fires_on_successful_and_failed_sensitive_opens():
    """T-P3-01"""
    result = run(
        [
            openat(30, 0.1, "/home/sandbox/.aws/credentials"),
            openat(30, 0.2, "/sandbox/project/.env", ok=False),
            openat(30, 0.3, "/home/sandbox/.npmrc"),
            openat(30, 0.4, "/usr/lib/x"),
        ]
    )
    r1 = {f.target: f for f in result.findings if f.rule_id == "PS-R1"}
    assert set(r1) == {"/home/sandbox/.aws/credentials", "/sandbox/project/.env"}
    creds, env = r1["/home/sandbox/.aws/credentials"], r1["/sandbox/project/.env"]
    assert creds.severity == "high"
    assert creds.extra == {"actions": ["read"], "succeeded": 1}
    assert creds.title == "Read of a sensitive credential file"
    assert env.extra["succeeded"] == 0
    assert env.title == "Attempted access to a sensitive file"
    assert env.evidence[0]["outcome"] == "failed"
    assert creds.evidence[0]["line"] == 1
    assert creds.evidence[0]["file"] == "raw/install.trace"


def test_r1_write_is_titled_as_write():
    """T-P3-01"""
    result = run([openat(30, 0.1, "/home/sandbox/.ssh/id_rsa", flags="O_WRONLY|O_CREAT")])
    (finding,) = result.findings
    assert finding.title == "Write to a sensitive file"


def test_r2_fires_on_inet_outcomes_but_not_on_unix_or_netlink():
    """T-P3-02"""
    result = run(
        [
            connect(30, 0.1, "203.0.113.10", 80, "-1 ENETUNREACH (Network is unreachable)"),
            connect(30, 0.2, "172.22.0.2", 8080, "-1 EINPROGRESS (Operation now in progress)"),
            connect(30, 0.3, "10.0.0.5", 443, "0"),
            f'30 {T0 + 0.4:.6f} connect(9<UNIX-STREAM:[2]>, {{sa_family=AF_UNIX, sun_path="/x"}}, '
            "110) = 0",
            f"30 {T0 + 0.5:.6f} bind(9<NETLINK:[3]>, {{sa_family=AF_NETLINK, nl_pid=0, "
            "nl_groups=00000000}, 12) = 0",
        ]
    )
    r2 = {f.target: f for f in result.findings if f.rule_id == "PS-R2"}
    assert set(r2) == {"203.0.113.10:80", "collector:8080", "10.0.0.5:443"}
    assert r2["203.0.113.10:80"].extra["outcomes"] == {"failed:ENETUNREACH": 1}
    assert r2["collector:8080"].extra["outcomes"] == {"in_progress": 1}
    assert r2["10.0.0.5:443"].extra["outcomes"] == {"connected": 1}
    assert all(f.severity == "medium" for f in r2.values())


def test_r3_uses_the_phase_allowlist_and_ignores_failed_exec():
    """T-P3-03"""
    lines = [
        execve(30, 0.1, "/usr/bin/uname"),
        execve(31, 0.2, "/bin/sh"),
        execve(32, 0.3, "/usr/bin/curl", ok=False),
    ]
    assert targets(run(lines, "install"), "PS-R3") == {"/usr/bin/uname"}
    assert targets(run(lines, "use"), "PS-R3") == {"/usr/bin/uname", "/bin/sh"}
    (uname,) = [f for f in run(lines).findings if f.rule_id == "PS-R3"]
    assert uname.extra["argv"] == ["uname", "-a"]


def test_r5_needs_the_same_thread_group_and_a_later_network_event():
    """T-P3-05"""
    creds = "/home/sandbox/.aws/credentials"
    unreach = "-1 ENETUNREACH (Network is unreachable)"
    same = run([openat(30, 0.1, creds), connect(30, 0.2, "203.0.113.10", 80, unreach)])
    (chain,) = [f for f in same.findings if f.rule_id == "PS-R5"]
    assert chain.target == creds
    assert chain.extra["endpoints"] == ["203.0.113.10:80"]
    assert chain.extra["tgid"] == 30
    network_id = next(f for f in same.findings if f.rule_id == "PS-R2").event_ids[0]
    assert "PS-R5" in same.rule_ids_by_event[network_id]

    other_tgid = run([openat(30, 0.1, creds), connect(41, 0.2, "203.0.113.10", 80, unreach)])
    assert targets(other_tgid, "PS-R5") == set()
    earlier = run([connect(30, 0.1, "203.0.113.10", 80, unreach), openat(30, 0.2, creds)])
    assert targets(earlier, "PS-R5") == set()


def test_deduplication_counts_first_time_and_caps_evidence():
    """T-P3-07"""
    creds = "/home/sandbox/.aws/credentials"
    lines = [openat(30, 0.5 + i / 10, creds) for i in range(7)]
    lines.insert(0, openat(30, 0.2, creds, ok=False))
    result = run(lines)
    (finding,) = [f for f in result.findings if f.rule_id == "PS-R1"]
    assert finding.count == 8
    assert finding.first_t_rel_s == 0.2
    assert len(finding.evidence) == MAX_EVIDENCE
    assert finding.evidence[0]["outcome"] == "failed"
    assert finding.extra["succeeded"] == 7
    assert len(finding.event_ids) == 8
    in_use = run(lines, "use")
    assert {(f.rule_id, f.phase) for f in in_use.findings} == {("PS-R1", "use")}


def test_finding_ids_follow_severity_phase_and_time_order():
    """T-P3-07"""
    lines = [
        execve(30, 0.1, "/usr/bin/uname"),
        connect(31, 0.2, "203.0.113.10", 80, "-1 ENETUNREACH (Network is unreachable)"),
        openat(32, 0.3, "/home/sandbox/.aws/credentials"),
        openat(32, 0.4, "/home/sandbox/.ssh/id_rsa"),
    ]
    install = events_from(lines, "install")
    use = events_from(lines, "use")
    first = evaluate(install + use, POLICY, NO_DELIVERY, {"install": T0, "use": T0})
    second = evaluate(use + install, POLICY, NO_DELIVERY, {"install": T0, "use": T0})
    order = [(f.id, f.severity, f.phase, f.rule_id, f.target) for f in first.findings]
    assert order == [(f.id, f.severity, f.phase, f.rule_id, f.target) for f in second.findings]
    assert [o[0] for o in order] == [f"F-{i:03d}" for i in range(1, 9)]
    assert order[:4] == [
        ("F-001", "high", "install", "PS-R1", "/home/sandbox/.aws/credentials"),
        ("F-002", "high", "install", "PS-R1", "/home/sandbox/.ssh/id_rsa"),
        ("F-003", "high", "use", "PS-R1", "/home/sandbox/.aws/credentials"),
        ("F-004", "high", "use", "PS-R1", "/home/sandbox/.ssh/id_rsa"),
    ]
    assert order[4:] == [
        ("F-005", "medium", "install", "PS-R3", "/usr/bin/uname"),
        ("F-006", "medium", "install", "PS-R2", "203.0.113.10:80"),
        ("F-007", "medium", "use", "PS-R3", "/usr/bin/uname"),
        ("F-008", "medium", "use", "PS-R2", "203.0.113.10:80"),
    ]
    round_tripped = type(first.findings[0]).from_dict(first.findings[0].to_dict())
    assert round_tripped == first.findings[0]


def test_benign_activity_produces_no_findings():
    """T-P3-01..03: noise and allowlisted programs stay quiet."""
    result = run(
        [
            execve(30, 0.1, "/usr/local/bin/node"),
            openat(30, 0.2, "/usr/lib/libc.so"),
            openat(30, 0.3, "/home/sandbox/.npmrc", ok=False),
            openat(30, 0.4, "/sandbox/project/package.json"),
        ]
    )
    assert result.findings == []
