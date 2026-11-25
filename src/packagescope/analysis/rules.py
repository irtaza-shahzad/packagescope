"""Security rules PS-R1..PS-R5 (DETECTION-RULES section 3)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

from packagescope.analysis.delivery import COLLECTOR_LOG, DeliveryResult
from packagescope.analysis.policy import Policy
from packagescope.models import Event, Finding, ProcessInfo

RULES: dict[str, tuple[str, str]] = {
    "PS-R1": ("Sensitive file access", "high"),
    "PS-R2": ("Network attempt", "medium"),
    "PS-R3": ("Unexpected program", "medium"),
    "PS-R4": ("Confirmed delivery", "high"),
    "PS-R5": ("Possible exfiltration chain", "high"),
}
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2}
PHASE_ORDER = {"install": 0, "use": 1, "unknown": 2}
MAX_EVIDENCE = 5
COLLECTOR_TARGET = "collector:8080"
PHASE_WORDS = {"install": "installation", "use": "use", "unknown": "an unknown phase"}


@dataclass
class _Hit:
    """One matching event (or collector request) before deduplication."""

    t_rel_s: float
    event: Event | None
    evidence: dict[str, Any]


@dataclass
class _Group:
    rule_id: str
    phase: str
    target: str
    hits: list[_Hit] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class RuleResult:
    findings: list[Finding]
    rule_ids_by_event: dict[str, list[str]]


def _event_evidence(event: Event, outcome: str) -> dict[str, Any]:
    return {**event.evidence.to_dict(), "event_id": event.id, "outcome": outcome}


def _succeeded(event: Event) -> str:
    return "succeeded" if event.success else "failed"


class _Collector:
    def __init__(self) -> None:
        self.groups: dict[tuple[str, str, str], _Group] = {}

    def add(self, rule_id: str, phase: str, target: str, hit: _Hit) -> _Group:
        key = (rule_id, phase, target)
        group = self.groups.get(key)
        if group is None:
            group = self.groups[key] = _Group(rule_id, phase, target)
        group.hits.append(hit)
        return group


def _sensitive(events: Iterable[Event], policy: Policy, out: _Collector) -> list[Event]:
    matched = [e for e in events if e.category == "file" and policy.is_sensitive(e.target)]
    for event in matched:
        hit = _Hit(event.t_rel_s, event, _event_evidence(event, _succeeded(event)))
        group = out.add("PS-R1", event.phase, event.target, hit)
        group.extra["actions"] = sorted({*group.extra.get("actions", []), event.action})
        group.extra["succeeded"] = group.extra.get("succeeded", 0) + int(event.success)
    return matched


def _network(events: Iterable[Event], out: _Collector) -> list[Event]:
    matched = [e for e in events if e.category == "network"]
    for event in matched:
        outcome = str(event.details.get("outcome", "unknown"))
        group = out.add(
            "PS-R2",
            event.phase,
            event.target,
            _Hit(event.t_rel_s, event, _event_evidence(event, outcome)),
        )
        outcomes = group.extra.setdefault("outcomes", {})
        outcomes[outcome] = outcomes.get(outcome, 0) + 1
    return matched


def _programs(events: Iterable[Event], policy: Policy, out: _Collector) -> None:
    for event in events:
        if event.category != "process" or not event.success:
            continue
        if event.target in policy.allowed_programs(event.phase):
            continue
        hit = _Hit(event.t_rel_s, event, _event_evidence(event, "succeeded"))
        group = out.add("PS-R3", event.phase, event.target, hit)
        group.extra.setdefault("argv", event.details.get("argv", []))


def _delivery(delivery: DeliveryResult, phase_starts: dict[str, float], out: _Collector) -> None:
    for request in delivery.requests:
        start = phase_starts.get(request.phase)
        t_rel = round(request.ts - start, 4) if start is not None else 0.0
        evidence = {
            "file": COLLECTOR_LOG.as_posix(),
            "line": request.line,
            "outcome": "canary_delivered" if request.canary_delivered else "received",
            "raw": request.raw,
        }
        group = out.add("PS-R4", request.phase, COLLECTOR_TARGET, _Hit(t_rel, None, evidence))
        extra = group.extra
        extra["requests"] = extra.get("requests", 0) + 1
        extra["canary_delivered"] = extra.get("canary_delivered", False) or request.canary_delivered
        extra["methods"] = sorted({*extra.get("methods", []), request.method})
        extra["paths"] = sorted({*extra.get("paths", []), request.path})
        extra["bytes"] = extra.get("bytes", 0) + request.body_len


def _chains(sensitive: list[Event], network: list[Event], out: _Collector) -> None:
    """PS-R5: a sensitive open followed later by a network event in the same phase and tgid."""
    for read in sensitive:
        later = [
            n
            for n in network
            if n.phase == read.phase and n.tgid == read.tgid and (n.ts, n.id) > (read.ts, read.id)
        ]
        if not later:
            continue
        hit = _Hit(read.t_rel_s, read, _event_evidence(read, _succeeded(read)))
        group = out.add("PS-R5", read.phase, read.target, hit)
        endpoints = set(group.extra.get("endpoints", []))
        endpoints.update(n.target for n in later)
        group.extra["endpoints"] = sorted(endpoints)
        group.extra["tgid"] = read.tgid
        group.extra.setdefault("network_event_ids", [])
        for n in later:
            if n.id not in group.extra["network_event_ids"]:
                group.extra["network_event_ids"].append(n.id)


def _describe(group: _Group, process: ProcessInfo | None) -> tuple[str, str]:
    who = process.display() if process is not None else "a process"
    phase = PHASE_WORDS.get(group.phase, group.phase)
    count = len(group.hits)
    if group.rule_id == "PS-R1":
        succeeded = group.extra["succeeded"]
        if set(group.extra["actions"]) & {"write", "create"}:
            title = "Write to a sensitive file"
        elif succeeded:
            title = "Read of a sensitive credential file"
        else:
            title = "Attempted access to a sensitive file"
        return title, (
            f"{who} opened {group.target} during {phase} ({count} attempt(s), {succeeded} "
            "succeeded). The path matches the sensitive-file policy."
        )
    if group.rule_id == "PS-R2":
        outcomes = ", ".join(f"{k} x{v}" for k, v in sorted(group.extra["outcomes"].items()))
        return "Network connection attempt", (
            f"{who} tried to reach {group.target} during {phase} ({outcomes}). This records an "
            "attempt; it does not by itself show that data was delivered."
        )
    if group.rule_id == "PS-R3":
        return "Unexpected program started", (
            f"{who} started {group.target} during {phase}; this program is not in the "
            f"{group.phase} allowlist of the policy."
        )
    if group.rule_id == "PS-R4":
        extra = group.extra
        canary = (
            "the request body contained this run's fake canary credential"
            if extra["canary_delivered"]
            else "the canary credential was not found in the request bodies"
        )
        return "Data delivered to the local collector", (
            f"The local test collector received {extra['requests']} request(s) "
            f"({', '.join(extra['methods'])} {', '.join(extra['paths'])}, {extra['bytes']} bytes) "
            f"during {phase}; {canary}."
        )
    endpoints = ", ".join(group.extra["endpoints"])
    return "Sensitive read followed by network activity", (
        f"{who} opened {group.target} and later, in the same process (thread group "
        f"{group.extra['tgid']}), contacted {endpoints} during {phase}."
    )


def evaluate(
    events: list[Event], policy: Policy, delivery: DeliveryResult, phase_starts: dict[str, float]
) -> RuleResult:
    out = _Collector()
    sensitive = _sensitive(events, policy, out)
    network = _network(events, out)
    _programs(events, policy, out)
    _delivery(delivery, phase_starts, out)
    _chains(sensitive, network, out)

    findings: list[Finding] = []
    rule_ids_by_event: dict[str, set[str]] = {}
    for group in out.groups.values():
        hits = sorted(group.hits, key=lambda h: (h.t_rel_s, h.evidence["line"]))
        first = hits[0]
        process = first.event.process if first.event is not None else None
        event_ids = [h.event.id for h in hits if h.event is not None]
        for event_id in event_ids + group.extra.get("network_event_ids", []):
            rule_ids_by_event.setdefault(event_id, set()).add(group.rule_id)
        name, severity = RULES[group.rule_id]
        title, description = _describe(group, process)
        findings.append(
            Finding(
                id="",
                rule_id=group.rule_id,
                rule_name=name,
                severity=severity,
                phase=group.phase,
                title=title,
                description=description,
                target=group.target,
                process=process,
                first_t_rel_s=first.t_rel_s,
                count=len(hits),
                event_ids=event_ids,
                evidence=[h.evidence for h in hits[:MAX_EVIDENCE]],
                extra=group.extra,
            )
        )
    findings.sort(
        key=lambda f: (
            SEVERITY_ORDER.get(f.severity, 9),
            PHASE_ORDER.get(f.phase, 9),
            f.first_t_rel_s,
            f.rule_id,
            f.target,
        )
    )
    for index, finding in enumerate(findings, start=1):
        finding.id = f"F-{index:03d}"
    return RuleResult(findings, {k: sorted(v) for k, v in rule_ids_by_event.items()})
