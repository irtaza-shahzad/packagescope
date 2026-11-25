"""Run assessment: phase status, delivery, rules, observed actions, completeness and verdict."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from packagescope.analysis import verdict as verdict_mod
from packagescope.analysis.delivery import COLLECTOR_LOG, DeliveryResult, analyze_delivery
from packagescope.analysis.observed import observed_actions
from packagescope.analysis.policy import Policy
from packagescope.analysis.rules import evaluate
from packagescope.analysis.verdict import Completeness, PhaseResult
from packagescope.models import Event, Finding, ObservedAction
from packagescope.trace.events import TraceAnalysis, read_phase_marks

PHASES = ("install", "use")


@dataclass
class Assessment:
    phases: list[PhaseResult]
    completeness: Completeness
    verdict: str
    exit_code: int
    findings: list[Finding]
    observed: list[ObservedAction]
    delivery: DeliveryResult
    events: list[Event]
    marks: dict[str, float]


def _exit_code(run_dir: Path, phase: str) -> int | None:
    try:
        return int((run_dir / "raw" / f"{phase}.exit").read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return None


def _trace_size(run_dir: Path, phase: str) -> int | None:
    path = run_dir / "raw" / f"{phase}.trace"
    return path.stat().st_size if path.is_file() else None


def assess_run(
    run_dir: Path, manifest: dict[str, Any], trace: TraceAnalysis, policy: Policy
) -> Assessment:
    marks = read_phase_marks(run_dir / "raw" / "phases.log")
    requested = set(manifest.get("phases_requested") or PHASES)
    watchdog_fired = bool(manifest.get("watchdog_fired"))
    network = manifest.get("network") or {}
    collector_ready = bool(network.get("collector_ready"))

    phases = [
        verdict_mod.phase_result(
            phase,
            requested=phase in requested,
            exit_code=_exit_code(run_dir, phase),
            marks=marks,
            trace_size=_trace_size(run_dir, phase),
            stats=trace.stats.get(phase),
            watchdog_fired=watchdog_fired,
        )
        for phase in PHASES
    ]
    delivery = analyze_delivery(run_dir, manifest.get("canary") or "", marks, collector_ready)
    phase_starts = {p: marks[f"{p}_start"] for p in PHASES if f"{p}_start" in marks}
    rules = evaluate(trace.events, policy, delivery, phase_starts)
    observed = observed_actions(trace.events, policy, rules.rule_ids_by_event)
    complete = verdict_mod.completeness(
        phases,
        collector_ready=collector_ready,
        collector_log_present=(run_dir / COLLECTOR_LOG).is_file(),
        harness_ended="harness_end" in marks,
        watchdog_fired=watchdog_fired,
    )
    verdict_value = verdict_mod.verdict(len(rules.findings), complete.value)
    return Assessment(
        phases=phases,
        completeness=complete,
        verdict=verdict_value,
        exit_code=verdict_mod.exit_code(verdict_value),
        findings=rules.findings,
        observed=observed,
        delivery=delivery,
        events=trace.events,
        marks=marks,
    )
