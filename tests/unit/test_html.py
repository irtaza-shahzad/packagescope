"""Standalone HTML reports and untrusted content escaping."""

from __future__ import annotations

import json
from copy import deepcopy

from packagescope.report import html
from tests.support import REPO_ROOT

REPORTS = REPO_ROOT / "tests" / "fixtures" / "reports"


def _report(scenario: str) -> dict:
    return json.loads((REPORTS / f"{scenario}.report.json").read_text(encoding="utf-8"))


def test_all_fixtures_have_coverage_and_disclaimer():
    """T-P6-05"""
    for path in REPORTS.glob("*.report.json"):
        report = json.loads(path.read_text(encoding="utf-8"))
        rendered = html.render_scan(report)
        assert "<h2>Coverage</h2>" in rendered
        for group in ("tested", "not_tested"):
            for item in report["coverage"][group]:
                assert item in rendered
        assert report["disclaimer"] in rendered


def test_html_is_standalone_with_no_scripts_or_external_assets():
    """T-P6-07"""
    rendered = html.render_scan(_report("S2-datefmt-demo-1.1.0"))
    assert "<style>" in rendered
    assert "<details>" in rendered
    assert "<script" not in rendered.lower()
    assert 'src="http' not in rendered.lower()
    assert '<link rel="stylesheet" href="http' not in rendered.lower()


def test_package_controlled_text_cannot_inject_html():
    """T-P6-08"""
    report = deepcopy(_report("S2-datefmt-demo-1.1.0"))
    payloads = ("<script>alert(1)</script>", '"><img src=x onerror=alert(1)>')
    report["findings"][0]["target"] = payloads[0]
    report["findings"][0]["process"]["argv"] = [payloads[1]]
    report["findings"][0]["evidence"][0]["raw"] = payloads[0] + payloads[1]
    report["network"]["deliveries"][0]["path"] = payloads[1]
    rendered = html.render_scan(report)
    for payload in payloads:
        assert payload not in rendered
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in rendered
    assert "&lt;img src=x onerror=alert(1)&gt;" in rendered
    assert "<script" not in rendered.lower()
    assert "<img" not in rendered.lower()


def test_incomplete_report_never_suggests_no_violation():
    """T-P6-04"""
    report = _report("S4-datefmt-demo-1.3.0")
    rendered = html.render_scan(report)
    assert "INCONCLUSIVE" in rendered
    assert "No rule violations observed" not in rendered
    for reason in report["incompleteness_reasons"]:
        assert report["incompleteness_texts"][reason] in rendered
    banner = rendered.split("</div>", 1)[0].split('<div class="banner', 1)[-1].casefold()
    assert "safe" not in banner
    assert "clean" not in banner
