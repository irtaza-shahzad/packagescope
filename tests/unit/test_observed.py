"""Observed-action aggregation (Phase 2, P2.7)."""

from __future__ import annotations

from packagescope.analysis.observed import is_observed, observed_actions
from packagescope.analysis.policy import load_policy
from packagescope.models import Event, Evidence, ProcessInfo

POLICY = load_policy()


def make(
    n: int,
    category: str,
    action: str,
    target: str,
    *,
    phase: str = "install",
    success: bool = True,
    t: float = 1.0,
    argv: list[str] | None = None,
) -> Event:
    argv = argv or ["node", "lib/setup.js"]
    return Event(
        id=f"{phase}-{n:06d}",
        phase=phase,
        category=category,
        action=action,
        syscall="x",
        ts=1000.0 + t,
        t_rel_s=t,
        pid=32,
        tgid=32,
        process=ProcessInfo(32, "/usr/local/bin/node", argv),
        target=target,
        signature=f"{category}:{action}:{target}",
        success=success,
        retval="0" if success else "-1",
        errno=None if success else "ENOENT",
        details={},
        evidence=Evidence("raw/install.trace", n, "raw"),
    )


def test_inclusion_rules():
    assert is_observed(make(1, "process", "exec", "/usr/bin/uname"), POLICY)
    assert not is_observed(make(2, "process", "exec", "/x", success=False), POLICY)
    assert is_observed(make(3, "network", "connect", "1.2.3.4:80", success=False), POLICY)
    assert is_observed(make(4, "file", "read", "/home/sandbox/.aws/credentials"), POLICY)
    assert is_observed(make(5, "file", "read", "/sandbox/project/.env"), POLICY)
    assert not is_observed(make(6, "file", "read", "/usr/lib/libc.so"), POLICY)
    assert is_observed(make(7, "file", "read", "/etc/passwd"), POLICY)
    assert not is_observed(make(8, "other", "x", "y"), POLICY)


def test_deduplicates_by_phase_and_signature_and_sorts():
    events = [
        make(1, "network", "connect", "collector:8080", t=2.0, success=False),
        make(2, "network", "connect", "collector:8080", t=1.5, argv=["node", "b.js"]),
        make(3, "file", "read", "/usr/lib/x.so"),
        make(1, "process", "exec", "/usr/local/bin/node", phase="use", t=0.1),
        make(4, "file", "read", "/home/sandbox/.aws/credentials", t=3.0),
    ]
    actions = observed_actions(events, POLICY, {"install-000002": ["PS-R2"]})
    assert [(a.phase, a.signature) for a in actions] == [
        ("install", "file:read:/home/sandbox/.aws/credentials"),
        ("install", "network:connect:collector:8080"),
        ("use", "process:exec:/usr/local/bin/node"),
    ]
    collector = actions[1]
    assert collector.count == 2
    assert collector.success_count == 1
    assert collector.first_t_rel_s == 1.5
    assert collector.processes == ["node b.js", "node lib/setup.js"]
    assert collector.rule_ids == ["PS-R2"]
    assert collector.event_ids == ["install-000001", "install-000002"]
    assert actions[0].rule_ids == []
    round_tripped = type(collector).from_dict(collector.to_dict())
    assert round_tripped == collector
