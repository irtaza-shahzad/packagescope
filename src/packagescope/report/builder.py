"""Assemble ``report.json`` (DATA-CONTRACTS section 7)."""

from __future__ import annotations

import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from packagescope.analysis import verdict as verdict_mod
from packagescope.analysis.assess import Assessment

SCHEMA_VERSION = "1.0"
REPORT_FILE = "report.json"
DISCLAIMER = (
    "PackageScope supports a decision to investigate or reject a package. It does not certify "
    "packages as safe. A result with no rule violations means only that no rule violation was "
    "observed in this completed test of the exercised functions."
)
NOT_TESTED = [
    "functions not called by the usage script",
    "behaviour that depends on time, date, environment or inputs not present in this test",
    "behaviour after the time limits",
    "other operating systems and Node versions",
]
PHASE_WORDS = {"install": "installation", "use": "use", "unknown": "an unknown phase"}


def advisory_placeholder(registry: bool) -> dict[str, Any]:
    """Fallback for callers without a catalog advisory snapshot."""
    if not registry:
        reason, text = "not_published", "package is not published to the npm registry"
    else:
        reason, text = "not_recorded", "no npm audit result has been recorded for this version"
    return {
        "status": "unavailable",
        "reason": reason,
        "reason_text": text,
        "counts": None,
        "advisories": [],
    }


def severity_counts(findings: list[Any]) -> dict[str, int]:
    counts = Counter(f.severity for f in findings)
    return {level: counts.get(level, 0) for level in ("high", "medium", "low")}


def _join_phases(phases: list[str]) -> str:
    words = [PHASE_WORDS.get(p, p) for p in phases]
    return " and ".join(words)


def headline(assessment: Assessment) -> str:
    findings = assessment.findings
    if findings:
        counts = severity_counts(findings)
        parts = ", ".join(f"{n} {level}" for level, n in counts.items() if n)
        phases = sorted(
            {f.phase for f in findings},
            key=lambda p: ("install", "use").index(p) if p in ("install", "use") else 9,
        )
        text = f"{len(findings)} finding(s) ({parts}) during {_join_phases(phases)}"
        if any(f.rule_id == "PS-R4" and f.extra.get("canary_delivered") for f in findings):
            text += "; canary credential delivered to local collector"
        if assessment.completeness.value != "complete":
            text += "; the test did not finish"
        return text + "."
    if assessment.verdict == verdict_mod.NO_VIOLATIONS_OBSERVED:
        return "No rule violations observed in this completed test."
    reasons = ", ".join(assessment.completeness.reasons) or "unknown"
    return f"Test incomplete ({reasons}); absence of findings means nothing."


def _network(assessment: Assessment) -> dict[str, Any]:
    attempts: Counter[tuple[str, str, str]] = Counter()
    for event in assessment.events:
        if event.category == "network":
            attempts[(event.phase, event.target, str(event.details.get("outcome")))] += 1
    return {
        "attempts": [
            {"count": n, "outcome": outcome, "phase": phase, "target": target}
            for (phase, target, outcome), n in sorted(attempts.items())
        ],
        "deliveries": [r.delivery_dict() for r in assessment.delivery.requests],
        "collector_available": assessment.delivery.available,
    }


def _coverage(manifest: dict[str, Any], assessment: Assessment) -> dict[str, list[str]]:
    tested: list[str] = []
    not_tested = list(NOT_TESTED)
    status = {p.phase: p.status for p in assessment.phases}
    if status.get("install") != "skipped":
        tested.append("npm install of the package tarball with lifecycle scripts enabled")
    else:
        not_tested.insert(0, "the installation phase (not requested)")
    usage = (manifest.get("usage_script") or {}).get("path")
    if status.get("use") == "skipped":
        not_tested.insert(0, "the use phase (not requested)")
    elif usage:
        tested.append(f"usage script {usage}")
    else:
        not_tested.insert(0, "the use phase (no usage script)")
    for phase in assessment.phases:
        if phase.status not in ("completed", "skipped"):
            not_tested.insert(0, f"the rest of the {phase.phase} phase ({phase.status})")
    return {"not_tested": not_tested, "tested": tested}


def build_scan_report(
    manifest: dict[str, Any],
    assessment: Assessment,
    *,
    registry: bool,
    timing: dict[str, float | None],
    generated_at: datetime | None = None,
    advisory: dict[str, Any] | None = None,
) -> dict[str, Any]:
    complete = assessment.completeness
    verdict_text = verdict_mod.VERDICT_TEXT[assessment.verdict]
    if assessment.verdict == verdict_mod.REVIEW_REQUIRED and complete.value != "complete":
        verdict_text = f"{verdict_text} {verdict_mod.INCOMPLETE_WITH_FINDINGS}"
    package = manifest.get("package") or {}
    return {
        "schema_version": SCHEMA_VERSION,
        "report_type": "scan",
        "generated_at": (generated_at or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "run_id": manifest.get("run_id"),
        "package": {
            "kind": package.get("kind"),
            "name": package.get("name"),
            "version": package.get("version"),
        },
        "verdict": assessment.verdict,
        "verdict_text": verdict_text,
        "completeness": complete.value,
        "incompleteness_reasons": list(complete.reasons),
        "incompleteness_texts": {code: verdict_mod.reason_text(code) for code in complete.reasons},
        "exit_code": assessment.exit_code,
        "headline": headline(assessment),
        "phases": [p.to_dict() for p in assessment.phases],
        "findings": [f.to_dict() for f in assessment.findings],
        "observed_actions": [a.to_dict() for a in assessment.observed],
        "network": _network(assessment),
        "advisory": advisory if advisory is not None else advisory_placeholder(registry),
        "coverage": _coverage(manifest, assessment),
        "timing": dict(timing),
        "stats": {
            "events": len(assessment.events),
            "findings_by_severity": severity_counts(assessment.findings),
            "observed_actions": len(assessment.observed),
        },
        "manifest_file": "manifest.json",
        "disclaimer": DISCLAIMER,
    }


def write_report(run_dir: Path, report: dict[str, Any]) -> Path:
    path = run_dir / REPORT_FILE
    path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return path
