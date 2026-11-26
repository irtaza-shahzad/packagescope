"""Readable version comparison coverage."""

from __future__ import annotations

import json
from copy import deepcopy

import pytest

from packagescope.report import html, markdown
from tests.support import REPO_ROOT

REPORTS = REPO_ROOT / "tests" / "fixtures" / "reports"


@pytest.mark.parametrize("scenario", ("C1", "C2", "C3"))
def test_comparison_fixtures_render_headline_verdict_and_changes(scenario: str):
    """T-P6-12"""
    (path,) = REPORTS.glob(f"{scenario}-*.comparison.json")
    comparison = json.loads(path.read_text(encoding="utf-8"))
    for rendered in (markdown.render_comparison(comparison), html.render_comparison(comparison)):
        assert comparison["headline"] in rendered
        assert comparison["verdict_change"]["from"] in rendered
        assert comparison["verdict_change"]["to"] in rendered
        assert "Added actions" in rendered
        assert "Phase-changed actions" in rendered
        for key in ("added", "phase_changed"):
            for item in comparison["changes"][key]:
                assert item["signature"] in rendered


def test_comparison_html_escapes_action_text_and_relative_links():
    """T-P6-08 / T-P6-12"""
    (path,) = REPORTS.glob("C1-*.comparison.json")
    comparison = deepcopy(json.loads(path.read_text(encoding="utf-8")))
    comparison["changes"]["added"][0]["signature"] = "<script>alert(1)</script>"
    rendered = html.render_comparison(
        comparison, {"old": "../old/report.html", "new": "../new/report.html"}
    )
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in rendered
    assert "<script" not in rendered.lower()
    assert 'href="../old/report.html"' in rendered
    assert 'href="../new/report.html"' in rendered
