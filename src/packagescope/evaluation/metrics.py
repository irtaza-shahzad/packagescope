"""Pure evaluation metrics computed against frozen ground truth and recorded audit JSON."""

from __future__ import annotations

import hashlib
import json
import statistics
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from packagescope import __version__
from packagescope.analysis.rules import RULES
from packagescope.catalog import load_catalog
from packagescope.evaluation.runner import ScenarioRun

TIMING_KEYS = ("sandbox_s", "install_s", "use_s", "analysis_s", "total_s")


def finding_identity(finding: dict[str, Any]) -> tuple[str, str, str]:
    """The identity frozen in EVALUATION-PLAN section 3."""
    return (str(finding["rule_id"]), str(finding["phase"]), str(finding["target"]))


def active_expectations(
    expected: Sequence[dict[str, Any]], active_rules: Iterable[str] = RULES
) -> list[dict[str, Any]]:
    """Exclude optional expectations only when their rule was cut from the tool."""
    enabled = set(active_rules)
    return [item for item in expected if not item.get("optional") or item["rule_id"] in enabled]


def detected(expected: dict[str, Any], findings: Sequence[dict[str, Any]]) -> bool:
    """Match finding identity and any explicitly frozen extra fields."""
    for finding in findings:
        if finding_identity(finding) != finding_identity(expected):
            continue
        if all(
            (finding.get("extra") or {}).get(key) == value
            for key, value in (expected.get("extra") or {}).items()
        ):
            return True
    return False


def timing_stats(values: Iterable[float | int | None]) -> dict[str, float] | None:
    """Return measured mean, median, min, max and sample stdev; zero for one value."""
    present = [float(value) for value in values if value is not None]
    if not present:
        return None
    return {
        "mean": round(statistics.mean(present), 3),
        "median": round(statistics.median(present), 3),
        "min": round(min(present), 3),
        "max": round(max(present), 3),
        "stdev": round(statistics.stdev(present), 3) if len(present) > 1 else 0.0,
    }


def signature_hash(report: dict[str, Any]) -> str:
    """Hash verdict and sorted finding/action signatures for consistency checks."""
    if report.get("report_type") == "comparison":
        changes = report.get("changes") or {}
        signatures = [
            (
                kind,
                item["signature"],
                tuple(item.get("old_phases") or []),
                tuple(item.get("new_phases") or []),
            )
            for kind in ("added", "removed", "phase_changed", "not_observed_incomplete")
            for item in changes.get(kind) or []
        ]
        findings = [
            (kind, finding_identity(item))
            for kind in ("new", "resolved", "persisting", "not_observed_incomplete")
            for item in (report.get("findings_delta") or {}).get(kind) or []
        ]
        verdict = report.get("verdict_change")
    else:
        signatures = [
            (item.get("signature"), item.get("phase"))
            for item in report.get("observed_actions") or []
        ]
        findings = [finding_identity(item) for item in report.get("findings") or []]
        verdict = report.get("verdict")
    payload = json.dumps(
        {
            "verdict": verdict,
            "signatures": sorted(set(signatures)),
            "findings": sorted(set(findings)),
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def audit_matches_raw(repo_root: Path, spec: str, report: dict[str, Any]) -> bool:
    """Independently compare the summary with the committed npm audit metadata."""
    target = load_catalog(repo_root).resolve(spec)
    if target.advisory is None or report.get("advisory", {}).get("status") != "available":
        return False
    try:
        raw = json.loads((repo_root / target.advisory).read_text(encoding="utf-8"))
        counts = raw["metadata"]["vulnerabilities"]
        vulnerabilities = raw["vulnerabilities"]
    except (OSError, ValueError, KeyError, TypeError):
        return False
    raw_ids = {
        str(item["source"])
        for vulnerability in vulnerabilities.values()
        for item in vulnerability.get("via") or []
        if isinstance(item, dict) and "source" in item
    }
    summary = report["advisory"]
    summary_ids = {str(item["source_id"]) for item in summary.get("advisories") or []}
    return summary.get("counts") == counts and summary_ids == raw_ids


def comparison_matches_truth(report: dict[str, Any], expected: dict[str, Any]) -> bool:
    """Check all declared comparison assertions, without changing expected values."""
    if report.get("comparison_status") != expected.get("expected_status"):
        return False
    if (
        "expected_verdict_change" in expected
        and [
            report["verdict_change"]["from"],
            report["verdict_change"]["to"],
        ]
        != expected["expected_verdict_change"]
    ):
        return False
    changes = report["changes"]
    for key, truth_key in (
        ("added", "must_add"),
        ("removed", "must_remove"),
        ("phase_changed", "must_phase_change"),
    ):
        found = {item["signature"] for item in changes[key]}
        if not set(expected.get(truth_key) or []).issubset(found):
            return False
        if truth_key in expected and not expected[truth_key] and found:
            return False
    if "added_phase" in expected and any(
        expected["added_phase"] not in item["new_phases"] for item in changes["added"]
    ):
        return False
    if "from" in expected or "to" in expected:
        for item in changes["phase_changed"]:
            if item["old_phases"] != expected.get("from") or item["new_phases"] != expected.get(
                "to"
            ):
                return False
    if len(report["findings_delta"]["new"]) > expected.get("max_new_findings", float("inf")):
        return False
    return not (
        "no_new_findings_in_phase" in expected
        and any(
            item["phase"] == expected["no_new_findings_in_phase"]
            for item in report["findings_delta"]["new"]
        )
    )


def _network_rows(reports: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    attempts: dict[tuple[str, str, str], int] = defaultdict(int)
    delivered: dict[str, bool] = defaultdict(bool)
    canary: dict[str, bool] = defaultdict(bool)
    collector_available = all(
        (report.get("network") or {}).get("collector_available") for report in reports
    )
    for report in reports:
        network = report.get("network") or {}
        for item in network.get("attempts") or []:
            attempts[(item["phase"], item["target"], item["outcome"])] += int(item["count"])
        for item in network.get("deliveries") or []:
            delivered[item["phase"]] = True
            canary[item["phase"]] |= bool(item.get("canary_delivered"))
    return [
        {
            "phase": phase,
            "endpoint": target,
            "outcome": outcome,
            "attempts": count,
            "delivery_confirmed": (delivered[phase] if target == "collector:8080" else False)
            if collector_available
            else None,
            "canary_delivered": (canary[phase] if target == "collector:8080" else False)
            if collector_available
            else None,
        }
        for (phase, target, outcome), count in sorted(attempts.items())
    ]


def compute(
    repo_root: Path,
    results: Sequence[ScenarioRun],
    ground_truth: dict[str, Any],
    *,
    repeats: int,
    git_commit: str,
    policy_sha256: str,
    image_id: str,
    input_sha256: dict[str, str],
    generated_at: datetime | None = None,
    active_rules: Iterable[str] = RULES,
) -> dict[str, Any]:
    """Compute every Phase 7 metric from archived reports and frozen expectations."""
    grouped: dict[str, list[ScenarioRun]] = defaultdict(list)
    for result in results:
        grouped[result.scenario_id].append(result)
    details: dict[str, dict[str, Any]] = {}
    total_expected = total_detected = false_alarms = unexpected = 0
    incomplete_good = incomplete_total = audit_good = audit_total = compare_good = compare_total = 0
    for scenario_id, runs in sorted(grouped.items()):
        scenario = runs[0].scenario
        truth = ground_truth["scenarios"][scenario_id]
        reports = [run.report for run in runs]
        counts = Counter(
            report.get("verdict", report.get("comparison_status")) for report in reports
        )
        hashes = [signature_hash(report) for report in reports]
        item: dict[str, Any] = {
            "runs": len(runs),
            "verdicts": dict(sorted(counts.items())),
            "consistent": len(set(hashes)) == 1,
            "distinct_signature_sets": len(set(hashes)),
            "report_files": [
                run.report_path.relative_to(run.report_path.parents[3]).as_posix() for run in runs
            ],
        }
        if scenario["type"] == "scan":
            item["expected_outcome_matches"] = sum(
                report["verdict"] == truth.get("expected_verdict")
                and report["completeness"] == truth.get("expected_completeness")
                for report in reports
            )
            item["completeness"] = dict(
                sorted(Counter(report["completeness"] for report in reports).items())
            )
            item["findings"] = [len(report["findings"]) for report in reports]
            item["timing_s"] = {
                key.removesuffix("_s"): timing_stats(
                    (report.get("timing") or {}).get(key) for report in reports
                )
                for key in TIMING_KEYS
            }
            expected = active_expectations(truth.get("expected_findings") or [], active_rules)
            if not scenario["benign"]:
                per_run = [
                    sum(detected(want, report["findings"]) for want in expected)
                    for report in reports
                ]
                found_expected = {finding_identity(want) for want in truth["expected_findings"]}
                extra = sum(
                    sum(
                        finding_identity(found) not in found_expected
                        for found in report["findings"]
                    )
                    for report in reports
                )
                item["detection"] = {
                    "expected": len(expected),
                    "detected_per_run": per_run,
                    "detected_min": min(per_run),
                    "detected_mean": round(statistics.mean(per_run), 3),
                    "rate": round(sum(per_run) / (len(expected) * len(reports)), 6)
                    if expected
                    else 1.0,
                    "by_finding": [
                        {
                            "rule_id": want["rule_id"],
                            "phase": want["phase"],
                            "target": want["target"],
                            "detected_runs": sum(
                                detected(want, report["findings"]) for report in reports
                            ),
                        }
                        for want in expected
                    ],
                }
                item["unexpected_findings"] = extra
                item["network"] = _network_rows(reports)
                total_expected += len(expected) * len(reports)
                total_detected += sum(per_run)
                unexpected += extra
            else:
                alarms = sum(len(report["findings"]) for report in reports)
                item["false_alarms"] = alarms
                false_alarms += alarms
            if scenario_id in ("S4", "S4b"):
                correct = sum(
                    report["verdict"] == "INCONCLUSIVE"
                    and report["completeness"] == truth["expected_completeness"]
                    and set(truth["expected_reasons"]).issubset(report["incompleteness_reasons"])
                    for report in reports
                )
                item["incomplete_handled_correctly"] = correct
                incomplete_good += correct
                incomplete_total += len(reports)
            if scenario_id.startswith("R"):
                correct = all(
                    audit_matches_raw(repo_root, scenario["package"], report) for report in reports
                )
                item["audit_accuracy"] = correct
                audit_good += int(correct)
                audit_total += 1
        else:
            correct = sum(comparison_matches_truth(report, truth) for report in reports)
            item["comparison_correctness"] = correct
            compare_good += correct
            compare_total += len(reports)
        details[scenario_id] = item
    totals = {
        "detection_rate": round(total_detected / total_expected, 6) if total_expected else None,
        "false_alarms_benign": false_alarms,
        "unexpected_findings": unexpected,
        "incomplete_handled_correctly": f"{incomplete_good}/{incomplete_total}",
        "consistency": f"{sum(item['consistent'] for item in details.values())}/{len(details)}",
        "audit_accuracy": f"{audit_good}/{audit_total}",
        "comparison_correctness": f"{compare_good}/{compare_total}",
        "s3_install_findings": sum(
            f["phase"] == "install" for run in grouped.get("S3", []) for f in run.report["findings"]
        ),
    }
    return {
        "schema_version": "1.0",
        "generated_at": (generated_at or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "runs_per_scenario": repeats,
        "tool_version": __version__,
        "git_commit": git_commit,
        "policy_sha256": policy_sha256,
        "image_id": image_id,
        "input_sha256": input_sha256,
        "scenarios": details,
        "totals": totals,
    }
