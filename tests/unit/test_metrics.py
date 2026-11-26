"""Evaluation metrics use frozen expectations and recorded audit evidence."""

from __future__ import annotations

import json
from pathlib import Path

from packagescope.evaluation.metrics import (
    audit_matches_raw,
    comparison_matches_truth,
    compute,
    signature_hash,
    timing_stats,
)
from packagescope.evaluation.outputs import write_outputs
from packagescope.evaluation.runner import ScenarioRun
from tests.support import REPO_ROOT


def _finding(rule: str, phase: str, target: str) -> dict:
    return {"rule_id": rule, "phase": phase, "target": target}


def _run(tmp_path: Path, scenario_id: str, repeat: int, report: dict, benign: bool) -> ScenarioRun:
    path = tmp_path / "scenarios" / scenario_id / f"repeat-{repeat}" / "report.json"
    return ScenarioRun(
        scenario_id,
        repeat,
        {"id": scenario_id, "type": "scan", "package": "datefmt-demo@1.0.0", "benign": benign},
        report,
        path,
    )


def _report(findings: list[dict], *, verdict: str = "REVIEW_REQUIRED") -> dict:
    return {
        "report_type": "scan",
        "verdict": verdict,
        "completeness": "complete",
        "incompleteness_reasons": [],
        "findings": findings,
        "observed_actions": [],
        "timing": {"total_s": 10.0},
    }


def _compute(tmp_path: Path, runs: list[ScenarioRun], truth: dict, *, rules=("PS-R1",)) -> dict:
    return compute(
        REPO_ROOT,
        runs,
        {"scenarios": truth},
        repeats=max(run.repeat for run in runs),
        git_commit="fixed",
        policy_sha256="fixed",
        image_id="fixed",
        input_sha256={},
        active_rules=rules,
    )


def test_detection_rate_uses_identity_and_optional_rule_cut(tmp_path: Path):
    """T-P7-01"""
    expected = [
        _finding("PS-R1", "install", "secret"),
        _finding("PS-R1", "use", "secret"),
        {**_finding("PS-R5", "install", "secret"), "optional": True},
    ]
    runs = [
        _run(tmp_path, "S2", 1, _report([_finding("PS-R1", "install", "secret")]), False),
        _run(tmp_path, "S2", 2, _report([_finding("PS-R1", "install", "secret")]), False),
    ]
    truth = {"S2": {"expected_findings": expected}}
    metric = _compute(tmp_path, runs, truth)["scenarios"]["S2"]["detection"]
    assert metric["expected"] == 2
    assert metric["detected_per_run"] == [1, 1]
    assert metric["rate"] == 0.5
    assert (
        _compute(tmp_path, runs, truth, rules=("PS-R1", "PS-R5"))["totals"]["detection_rate"]
        == 0.333333
    )


def test_false_alarms_and_unexpected_findings_are_distinct(tmp_path: Path):
    """T-P7-02"""
    expected = _finding("PS-R1", "install", "secret")
    other = _finding("PS-R2", "install", "endpoint")
    runs = [
        _run(tmp_path, "S1", 1, _report([other], verdict="REVIEW_REQUIRED"), True),
        _run(tmp_path, "S2", 1, _report([expected, other]), False),
    ]
    metrics = _compute(tmp_path, runs, {"S1": {}, "S2": {"expected_findings": [expected]}})
    assert metrics["totals"]["false_alarms_benign"] == 1
    assert metrics["totals"]["unexpected_findings"] == 1
    assert metrics["scenarios"]["S2"]["detection"]["rate"] == 1.0


def test_consistency_uses_verdict_findings_and_observed_actions(tmp_path: Path):
    """T-P7-03"""
    first = _report([])
    second = _report([])
    runs = [_run(tmp_path, "S1", 1, first, True), _run(tmp_path, "S1", 2, second, True)]
    truth = {"S1": {}}
    assert _compute(tmp_path, runs, truth)["scenarios"]["S1"]["consistent"]
    second["observed_actions"] = [{"signature": "file:read:other", "phase": "use"}]
    item = _compute(tmp_path, runs, truth)["scenarios"]["S1"]
    assert not item["consistent"]
    assert item["distinct_signature_sets"] == 2
    assert signature_hash(first) != signature_hash(second)


def test_incomplete_runs_never_count_clean_verdict_as_correct(tmp_path: Path):
    """T-P7-04"""
    runs = []
    truth = {}
    for scenario_id, reason in (("S4", "use_timed_out"), ("S4b", "use_failed")):
        truth[scenario_id] = {"expected_completeness": "incomplete", "expected_reasons": [reason]}
        for repeat in (1, 2):
            report = _report([], verdict="INCONCLUSIVE")
            report.update(completeness="incomplete", incompleteness_reasons=[reason])
            runs.append(_run(tmp_path, scenario_id, repeat, report, True))
    assert _compute(tmp_path, runs, truth)["totals"]["incomplete_handled_correctly"] == "4/4"
    runs[0].report["verdict"] = "NO_VIOLATIONS_OBSERVED"
    assert _compute(tmp_path, runs, truth)["totals"]["incomplete_handled_correctly"] == "3/4"


def test_timing_statistics_include_sample_stdev_and_single_run():
    """T-P7-05"""
    assert timing_stats([2, 4, 6]) == {
        "mean": 4.0,
        "median": 4.0,
        "min": 2.0,
        "max": 6.0,
        "stdev": 2.0,
    }
    assert timing_stats([7])["stdev"] == 0.0
    assert timing_stats([None]) is None


def test_audit_accuracy_compares_raw_metadata_and_source_ids():
    """T-P7-07"""
    from packagescope.catalog import load_catalog

    for spec in ("lodash@4.17.20", "lodash@4.17.21", "minimist@1.2.5", "minimist@1.2.8"):
        target = load_catalog(REPO_ROOT).resolve(spec)
        raw = json.loads((REPO_ROOT / target.advisory).read_text(encoding="utf-8"))
        source_ids = {
            str(item["source"])
            for vulnerability in raw["vulnerabilities"].values()
            for item in vulnerability.get("via") or []
            if isinstance(item, dict) and "source" in item
        }
        summary = {
            "status": "available",
            "counts": raw["metadata"]["vulnerabilities"],
            "advisories": [{"source_id": source_id} for source_id in source_ids],
        }
        assert audit_matches_raw(REPO_ROOT, spec, {"advisory": summary})
        summary["counts"] = {**summary["counts"], "total": -1}
        assert not audit_matches_raw(REPO_ROOT, spec, {"advisory": summary})


def test_empty_comparison_expectations_require_no_added_or_removed_signatures():
    report = {
        "comparison_status": "conclusive",
        "changes": {"added": [], "removed": [], "phase_changed": []},
        "findings_delta": {"new": []},
    }
    truth = {
        "expected_status": "conclusive",
        "must_add": [],
        "must_remove": [],
        "max_new_findings": 0,
    }
    assert comparison_matches_truth(report, truth)
    report["changes"]["added"] = [{"signature": "unexpected"}]
    assert not comparison_matches_truth(report, truth)


def test_outputs_preserve_report_links_and_mark_unselected_targets(tmp_path: Path):
    report = _report([], verdict="NO_VIOLATIONS_OBSERVED")
    run = _run(tmp_path, "S1", 1, report, True)
    metrics = _compute(
        tmp_path,
        [run],
        {"S1": {"expected_verdict": "NO_VIOLATIONS_OBSERVED", "expected_completeness": "complete"}},
    )
    checks = write_outputs(tmp_path, [run], metrics)
    assert checks["false_alarms_zero"] is True
    assert checks["detection_every_run"] is None
    assert "not evaluated" in (tmp_path / "summary.md").read_text(encoding="utf-8")
    assert "scenarios/S1/repeat-1/report.json" in (tmp_path / "runs.csv").read_text(
        encoding="utf-8"
    )
