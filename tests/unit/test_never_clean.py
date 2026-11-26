"""Readable reports must not disguise incomplete scans as clean outcomes."""

from __future__ import annotations

import json

from packagescope.report import markdown
from tests.support import REPO_ROOT

REPORTS = REPO_ROOT / "tests" / "fixtures" / "reports"


def test_incomplete_s4_has_reasons_and_no_clean_claim():
    """T-P6-04"""
    path = REPORTS / "S4-datefmt-demo-1.3.0.report.json"
    report = json.loads(path.read_text(encoding="utf-8"))
    rendered = markdown.render_scan(report)
    assert "INCONCLUSIVE" in rendered
    for reason in report["incompleteness_reasons"]:
        assert report["incompleteness_texts"][reason] in rendered
    assert "No rule violations observed" not in rendered
    banner = rendered.split("## Known advisories", 1)[0].casefold()
    assert "safe" not in banner
    assert "clean" not in banner
