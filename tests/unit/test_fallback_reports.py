"""Committed demo reports remain self-contained and offline re-renderable."""

from __future__ import annotations

import re
import shutil
from urllib.parse import unquote

from packagescope.report.files import render_directory
from tests.support import REPO_ROOT

FALLBACK = REPO_ROOT / "docs" / "demo" / "fallback"


def test_fallback_reports_rerender_byte_identically_and_links_resolve(tmp_path):
    """T-P6-10, T-P8-05"""
    copied = tmp_path / "fallback"
    shutil.copytree(FALLBACK, copied)
    scan_dirs = [path for path in copied.iterdir() if (path / "report.json").is_file()]
    comparison_dirs = [path for path in copied.iterdir() if (path / "comparison.json").is_file()]
    assert len(scan_dirs) == 5
    assert len(comparison_dirs) == 3
    r1 = copied / "20261126T114245Z-lodash-4.17.20-25df"
    final_r1 = REPO_ROOT / "evaluation" / "results" / "final" / "scenarios" / "R1" / "repeat-1"
    for name in ("report.json", "manifest.json"):
        assert (r1 / name).read_bytes() == (final_r1 / name).read_bytes()
    assert (copied / "summary.md").read_bytes() == (
        REPO_ROOT / "evaluation" / "results" / "final" / "summary.md"
    ).read_bytes()
    for directory in scan_dirs + comparison_dirs:
        expected = {path.name: path.read_bytes() for path in directory.glob("*.md")}
        expected.update({path.name: path.read_bytes() for path in directory.glob("*.html")})
        render_directory(directory, frozenset({"json", "md", "html"}))
        assert {name: (directory / name).read_bytes() for name in expected} == expected
    for directory in comparison_dirs:
        html = (directory / "comparison.html").read_text(encoding="utf-8")
        links = re.findall(r'<a href="([^"]+)" rel="noreferrer">Scan report</a>', html)
        assert len(links) == 2
        assert all((directory / unquote(link)).is_file() for link in links)
