"""The parser on real Phase 1 sandbox traces (Phase 2)."""

from __future__ import annotations

import json

import pytest

from packagescope.analysis.observed import observed_actions
from packagescope.analysis.policy import load_policy
from packagescope.models import Event
from packagescope.trace import events as ev
from packagescope.trace import parser
from tests.support import REPO_ROOT

TRACES = REPO_ROOT / "tests" / "fixtures" / "traces"
CREDS = "file:read:/home/sandbox/.aws/credentials"


def fixture_events(version: str) -> list[Event]:
    manifest = json.loads((TRACES / f"datefmt-demo-{version}.manifest.json").read_text("utf-8"))
    marks = ev.read_phase_marks(TRACES / f"datefmt-demo-{version}.phases.log")
    normalizer = ev.normalizer_for(manifest, load_policy().endpoint_labels)
    events: list[Event] = []
    for phase in ("install", "use"):
        result = parser.parse_file(TRACES / f"datefmt-demo-{version}.{phase}.trace")
        events += ev.build_events(
            result.records,
            phase=phase,
            evidence_file=f"raw/{phase}.trace",
            phase_start=marks.get(f"{phase}_start"),
            normalizer=normalizer,
        )
    return events


@pytest.mark.parametrize(
    "name",
    [
        "datefmt-demo-1.0.0.install.trace",
        "datefmt-demo-1.0.0.use.trace",
        "datefmt-demo-1.1.0.install.trace",
        "datefmt-demo-1.1.0.use.trace",
    ],
)
def test_real_fixture_unparsed_ratio_below_one_percent(name):
    """T-P2-10"""
    stats = parser.parse_file(TRACES / name).stats
    assert stats.lines > 0
    assert stats.unparsed_ratio < 0.01, stats.unparsed_samples


def test_malicious_fixture_has_credentials_read_by_node():
    """T-P2-10"""
    hits = [e for e in fixture_events("1.1.0") if e.signature == CREDS]
    assert len(hits) == 1
    (hit,) = hits
    assert hit.phase == "install"
    assert hit.success is True
    assert hit.process.exe == "/usr/local/bin/node"
    assert hit.process.argv == ["node", "lib/setup.js"]
    assert hit.evidence.file == "raw/install.trace"
    assert "/home/sandbox/.aws/credentials" in hit.evidence.raw
    trace_lines = (TRACES / "datefmt-demo-1.1.0.install.trace").read_text("utf-8").splitlines()
    assert trace_lines[hit.evidence.line - 1] == hit.evidence.raw


def test_benign_fixture_has_no_credentials_event():
    """T-P2-10"""
    events = fixture_events("1.0.0")
    assert events
    assert not any(e.signature == CREDS for e in events)
    assert not any(e.category == "network" for e in events)


def test_malicious_fixture_network_and_exec_events():
    """T-P2-10"""
    events = fixture_events("1.1.0")
    network = {e.target: e.details["outcome"] for e in events if e.category == "network"}
    assert network == {
        "203.0.113.10:80": "failed:ENETUNREACH",
        "dns-resolver:53": "connected",
        "collector:8080": "in_progress",
    }
    execs = {e.target for e in events if e.category == "process" and e.success}
    assert "/usr/bin/uname" in execs
    assert "/usr/bin/sh" in execs


@pytest.mark.parametrize("version", ["1.0.0", "1.1.0"])
def test_relative_time_is_monotonic_within_each_phase(version):
    """T-P2-10 (FR-MON-04)"""
    events = fixture_events(version)
    for phase in ("install", "use"):
        times = [e.t_rel_s for e in events if e.phase == phase]
        assert times
        assert times[0] >= 0
        assert times == sorted(times)


def test_observed_actions_on_fixtures():
    """T-P2-10"""
    policy = load_policy()
    malicious = {a.signature for a in observed_actions(fixture_events("1.1.0"), policy)}
    benign = {a.signature for a in observed_actions(fixture_events("1.0.0"), policy)}
    assert CREDS in malicious
    assert "network:connect:collector:8080" in malicious
    assert "process:exec:/usr/bin/uname" in malicious
    assert not any(sig.startswith("network:") for sig in benign)
    assert CREDS not in benign
