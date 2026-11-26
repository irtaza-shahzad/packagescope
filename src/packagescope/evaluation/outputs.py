"""Write reviewable evaluation outputs and check the frozen evaluation targets."""

from __future__ import annotations

import csv
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from packagescope.evaluation.metrics import TIMING_KEYS, signature_hash
from packagescope.evaluation.runner import ScenarioRun

CSV_FIELDS = (
    "scenario",
    "repeat",
    "verdict",
    "completeness",
    "findings",
    "signature_hash",
    *TIMING_KEYS,
    "report_file",
)


def target_checks(metrics: dict[str, Any]) -> dict[str, bool | None]:
    """Check selected scenario targets; None means the relevant scenario was not run."""
    details = metrics["scenarios"]
    malicious = [details[key] for key in ("S2", "S3") if key in details]
    benign = [details[key] for key in ("S1", "S4", "S4b", "R1", "R2", "R3", "R4") if key in details]
    incomplete = [details[key] for key in ("S4", "S4b") if key in details]
    real = [details[key] for key in ("R1", "R2", "R3", "R4") if key in details]
    comparisons = [details[key] for key in ("C1", "C2", "C3", "C4") if key in details]
    scan_items = [item for item in details.values() if "completeness" in item]
    timed = [
        item
        for key, item in details.items()
        if key != "S4" and "timing_s" in item and item["timing_s"]["total"] is not None
    ]
    return {
        "detection_every_run": all(
            item["detection"]["detected_min"] == item["detection"]["expected"] for item in malicious
        )
        if malicious
        else None,
        "s3_install_findings_zero": metrics["totals"]["s3_install_findings"] == 0
        if "S3" in details
        else None,
        "false_alarms_zero": all(item["false_alarms"] == 0 for item in benign) if benign else None,
        "unexpected_findings_zero": all(item["unexpected_findings"] == 0 for item in malicious)
        if malicious
        else None,
        "incomplete_correct": all(
            item["incomplete_handled_correctly"] == item["runs"] for item in incomplete
        )
        if incomplete
        else None,
        "consistent": all(item["consistent"] for item in details.values()) if details else None,
        "audit_accuracy": all(item["audit_accuracy"] for item in real) if real else None,
        "comparison_correctness": all(
            item["comparison_correctness"] == item["runs"] for item in comparisons
        )
        if comparisons
        else None,
        "expected_scan_outcomes": all(
            item["expected_outcome_matches"] == item["runs"] for item in scan_items
        )
        if scan_items
        else None,
        "mean_total_under_60_s": all(item["timing_s"]["total"]["mean"] < 60 for item in timed)
        if timed
        else None,
    }


def _table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines.extend("| " + " | ".join(str(value) for value in row) + " |" for row in rows)
    return lines


def _section(lines: list[str], title: str, headers: Sequence[str], rows: list[list[Any]]) -> None:
    lines.extend([f"## {title}", "", *_table(headers, rows or [["—"] * len(headers)]), ""])


def summary_markdown(metrics: dict[str, Any], checks: dict[str, bool | None]) -> str:
    """Render the ten review tables specified by EVALUATION-PLAN section 6."""
    details = metrics["scenarios"]
    lines = ["# PackageScope Evaluation Summary", ""]
    _section(
        lines,
        "Environment",
        ["Field", "Value"],
        [
            ["Generated UTC", metrics["generated_at"]],
            ["Git commit", metrics["git_commit"]],
            ["Tool version", metrics["tool_version"]],
            ["Image ID", metrics["image_id"]],
            ["Policy SHA-256", metrics["policy_sha256"]],
            ["Runs per scenario", metrics["runs_per_scenario"]],
            *[
                [f"Input SHA-256: {key}", value]
                for key, value in sorted(metrics["input_sha256"].items())
            ],
        ],
    )
    _section(
        lines,
        "Scenario results",
        [
            "Scenario",
            "Runs",
            "Verdicts/statuses",
            "Completeness",
            "Expected findings",
            "Observed findings",
            "Consistent",
        ],
        [
            [
                key,
                item["runs"],
                ", ".join(f"{v}:{n}" for v, n in item["verdicts"].items()),
                ", ".join(f"{v}:{n}" for v, n in item.get("completeness", {}).items()) or "—",
                item["detection"]["expected"]
                if "detection" in item
                else 0
                if "findings" in item
                else "—",
                ", ".join(map(str, item.get("findings", []))) or "—",
                item["consistent"],
            ]
            for key, item in sorted(details.items())
        ],
    )
    _section(
        lines,
        "Detection",
        ["Scenario", "Expected finding", "Detected runs"],
        [
            [
                key,
                f"{want['rule_id']} {want['phase']} {want['target']}",
                f"{want['detected_runs']}/{item['runs']}",
            ]
            for key, item in sorted(details.items())
            if "detection" in item
            for want in item["detection"]["by_finding"]
        ],
    )
    _section(
        lines,
        "False alarms and unexpected findings",
        ["Scenario", "False alarms", "Unexpected"],
        [
            [key, item.get("false_alarms", "—"), item.get("unexpected_findings", "—")]
            for key, item in sorted(details.items())
            if "false_alarms" in item or "unexpected_findings" in item
        ],
    )
    _section(
        lines,
        "Incomplete handling",
        ["Scenario", "Correct", "Runs"],
        [
            [key, item["incomplete_handled_correctly"], item["runs"]]
            for key, item in sorted(details.items())
            if "incomplete_handled_correctly" in item
        ],
    )
    _section(
        lines,
        "Network attempts and deliveries",
        ["Scenario", "Phase", "Endpoint", "Outcome", "Attempts", "Delivered", "Canary delivered"],
        [
            [
                key,
                row["phase"],
                row["endpoint"],
                row["outcome"],
                row["attempts"],
                row["delivery_confirmed"],
                row["canary_delivered"],
            ]
            for key, item in sorted(details.items())
            for row in item.get("network", [])
        ],
    )
    _section(
        lines,
        "Recorded audit accuracy",
        ["Scenario", "Matches raw audit"],
        [
            [key, item["audit_accuracy"]]
            for key, item in sorted(details.items())
            if "audit_accuracy" in item
        ],
    )
    _section(
        lines,
        "Comparison correctness",
        ["Scenario", "Correct runs", "Runs"],
        [
            [key, item["comparison_correctness"], item["runs"]]
            for key, item in sorted(details.items())
            if "comparison_correctness" in item
        ],
    )
    _section(
        lines,
        "Timing (seconds)",
        ["Scenario", "Phase", "Mean", "Median", "Min", "Max", "Stdev"],
        [
            [key, phase, *(stats[field] for field in ("mean", "median", "min", "max", "stdev"))]
            for key, item in sorted(details.items())
            for phase, stats in item.get("timing_s", {}).items()
            if stats is not None
        ],
    )
    _section(
        lines,
        "Target checks",
        ["Target", "Result"],
        [
            [
                key.replace("_", " "),
                "not evaluated" if value is None else "met" if value else "missed",
            ]
            for key, value in checks.items()
        ],
    )
    lines.extend(
        [
            "Evidence: JSON reports are in `scenarios/`; one row per run is in `runs.csv`.",
            "",
        ]
    )
    return "\n".join(lines)


def write_outputs(
    out_dir: Path, results: Sequence[ScenarioRun], metrics: dict[str, Any]
) -> dict[str, bool | None]:
    """Write deterministic JSON, Markdown and CSV in the evaluation result directory."""
    out_dir.mkdir(parents=True, exist_ok=True)
    checks = target_checks(metrics)
    (out_dir / "metrics.json").write_text(
        json.dumps(
            {**metrics, "target_checks": checks}, ensure_ascii=False, indent=2, sort_keys=True
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (out_dir / "summary.md").write_text(
        summary_markdown(metrics, checks), encoding="utf-8", newline="\n"
    )
    with (out_dir / "runs.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, lineterminator="\n")
        writer.writeheader()
        for run in results:
            report = run.report
            timing = report.get("timing") or {}
            writer.writerow(
                {
                    "scenario": run.scenario_id,
                    "repeat": run.repeat,
                    "verdict": report.get("verdict", report.get("comparison_status")),
                    "completeness": report.get("completeness", ""),
                    "findings": len(report.get("findings") or []),
                    "signature_hash": signature_hash(report),
                    **{key: timing.get(key, "") for key in TIMING_KEYS},
                    "report_file": run.report_path.relative_to(out_dir).as_posix(),
                }
            )
    return checks
