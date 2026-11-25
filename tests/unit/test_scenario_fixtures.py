"""Recorded Phase 3 fixtures: the S3 use-phase trace and one report.json per scenario (P3.11)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from packagescope.analysis.delivery import COLLECTOR_LOG, analyze_delivery
from packagescope.analysis.policy import load_policy
from packagescope.analysis.rules import evaluate
from packagescope.report import console
from packagescope.trace import events as ev
from packagescope.trace import parser
from tests.support import REPO_ROOT

FIXTURES = REPO_ROOT / "tests" / "fixtures"
TRACES = FIXTURES / "traces"
REPORTS = FIXTURES / "reports"
GROUND_TRUTH_KEYS = {
    ("PS-R1", "/home/sandbox/.aws/credentials"),
    ("PS-R2", "203.0.113.10:80"),
    ("PS-R2", "dns-resolver:53"),
    ("PS-R2", "collector:8080"),
    ("PS-R3", "/usr/bin/uname"),
    ("PS-R4", "collector:8080"),
}
SCENARIOS = {
    "S1-datefmt-demo-1.0.0": ("NO_VIOLATIONS_OBSERVED", "complete", [], None),
    "S2-datefmt-demo-1.1.0": ("REVIEW_REQUIRED", "complete", [], "install"),
    "S3-datefmt-demo-1.2.0": ("REVIEW_REQUIRED", "complete", [], "use"),
    "S4-datefmt-demo-1.3.0": ("INCONCLUSIVE", "incomplete", ["use_timed_out"], None),
    "S4b-datefmt-demo-1.0.0-failure-crash": ("INCONCLUSIVE", "incomplete", ["use_failed"], None),
}


def test_s3_use_trace_yields_use_phase_ground_truth(tmp_path: Path):
    """T-P3-12 (offline, recorded 1.2.0 use phase)"""
    manifest = json.loads((TRACES / "datefmt-demo-1.2.0.manifest.json").read_text("utf-8"))
    marks = ev.read_phase_marks(TRACES / "datefmt-demo-1.2.0.phases.log")
    policy = load_policy()
    parsed = parser.parse_file(TRACES / "datefmt-demo-1.2.0.use.trace")
    assert parsed.stats.unparsed_ratio < 0.01
    events = ev.build_events(
        parsed.records,
        phase="use",
        evidence_file="raw/use.trace",
        phase_start=marks["use_start"],
        normalizer=ev.normalizer_for(manifest, policy.endpoint_labels),
    )
    log = tmp_path / COLLECTOR_LOG
    log.parent.mkdir(parents=True)
    shutil.copyfile(FIXTURES / "collector" / "datefmt-demo-1.2.0.collector.jsonl", log)
    delivery = analyze_delivery(tmp_path, manifest["canary"], marks)
    result = evaluate(events, policy, delivery, {"use": marks["use_start"]})
    keys = {(f.rule_id, f.target) for f in result.findings if f.rule_id != "PS-R5"}
    assert keys == GROUND_TRUTH_KEYS
    assert {f.phase for f in result.findings} == {"use"}
    r4 = next(f for f in result.findings if f.rule_id == "PS-R4")
    assert r4.extra["canary_delivered"] is True
    r1 = next(f for f in result.findings if f.rule_id == "PS-R1")
    assert r1.process is not None and r1.process.argv == ["node", "usage.js"]


@pytest.mark.parametrize("name", sorted(SCENARIOS))
def test_scenario_report_fixtures_match_expectations(name: str):
    """T-P3-10..13, T-P3-20 (recorded reports, used by Phase 4/6 tests)"""
    verdict, completeness, reasons, finding_phase = SCENARIOS[name]
    report = json.loads((REPORTS / f"{name}.report.json").read_text(encoding="utf-8"))
    assert report["verdict"] == verdict
    assert report["completeness"] == completeness
    assert report["incompleteness_reasons"] == reasons
    assert set(report["incompleteness_texts"]) == set(reasons)
    assert report["exit_code"] == {"NO_VIOLATIONS_OBSERVED": 0, "REVIEW_REQUIRED": 1}.get(
        verdict, 3
    )
    findings = report["findings"]
    if finding_phase is None:
        assert findings == []
    else:
        assert {(f["rule_id"], f["target"]) for f in findings} >= GROUND_TRUTH_KEYS
        assert {f["phase"] for f in findings} == {finding_phase}
        assert all(f["evidence"] for f in findings)
        r4 = next(f for f in findings if f["rule_id"] == "PS-R4")
        assert r4["extra"]["canary_delivered"] is True
    lines = console.scan_summary(name, report, "report.json")
    assert all(line.isascii() for line in lines)
