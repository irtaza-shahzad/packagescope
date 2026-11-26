"""Markdown report contract and injection resistance."""

from __future__ import annotations

import json
from copy import deepcopy

from packagescope.report import markdown
from tests.support import REPO_ROOT

REPORTS = REPO_ROOT / "tests" / "fixtures" / "reports"


def _report(scenario: str) -> dict:
    return json.loads((REPORTS / f"{scenario}.report.json").read_text(encoding="utf-8"))


def test_s2_matches_reviewed_golden_file():
    """T-P6-02"""
    expected = (REPORTS / "S2.report.md").read_text(encoding="utf-8")
    assert markdown.render_scan(_report("S2-datefmt-demo-1.1.0")) == expected


def test_every_finding_has_rule_phase_time_process_and_evidence():
    """T-P6-03"""
    report = _report("S2-datefmt-demo-1.1.0")
    rendered = markdown.render_scan(report)
    for finding in report["findings"]:
        for value in (
            finding["rule_id"],
            finding["severity"],
            finding["phase"],
            finding["target"],
        ):
            assert value in rendered
        process = finding.get("process") or {}
        assert (process.get("argv") or ["unknown"])[-1] in rendered
        assert f"+{finding['first_t_rel_s']:.2f}s" in rendered
        for evidence in finding["evidence"]:
            assert f"{evidence['file']}:{evidence['line']}" in rendered
            assert evidence["raw"] in rendered


def test_coverage_and_disclaimer_are_present_in_all_scan_fixtures():
    """T-P6-05"""
    for path in REPORTS.glob("*.report.json"):
        report = json.loads(path.read_text(encoding="utf-8"))
        rendered = markdown.render_scan(report)
        assert "## Coverage" in rendered
        for group in ("tested", "not_tested"):
            for item in report["coverage"][group]:
                assert item in rendered
        assert report["disclaimer"] in rendered


def test_network_attempts_and_deliveries_are_separate():
    """T-P6-06"""
    rendered = markdown.render_scan(_report("S2-datefmt-demo-1.1.0"))
    attempts = rendered.split("## Network attempts", 1)[1].split("## Confirmed deliveries", 1)[0]
    deliveries = rendered.split("## Confirmed deliveries", 1)[1].split("## Observed actions", 1)[0]
    assert "203.0.113.10:80" in attempts
    assert "203.0.113.10:80" not in deliveries
    assert "collector:8080" in attempts
    assert "/collect" in deliveries
    assert "True" in deliveries


def test_untrusted_backticks_and_pipes_stay_inside_markdown_cells():
    """T-P6-09"""
    report = deepcopy(_report("S2-datefmt-demo-1.1.0"))
    report["findings"][0]["target"] = "odd | path ` value `` end"
    report["findings"][0]["evidence"][0]["raw"] = "start\n```\nend"
    rendered = markdown.render_scan(report)
    assert "odd \\| path ` value `` end" in rendered
    assert "```odd" in rendered
    assert "````\nstart\n```\nend\n````" in rendered
