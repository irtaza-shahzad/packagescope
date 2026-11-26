"""Offline report re-rendering from saved JSON."""

from __future__ import annotations

import json
import shutil

from packagescope import cli
from packagescope.report import html, markdown
from tests.support import REPO_ROOT

REPORTS = REPO_ROOT / "tests" / "fixtures" / "reports"


def test_report_command_regenerates_identical_markdown_and_html(tmp_path, capsys):
    """T-P6-10"""
    source = REPORTS / "S2-datefmt-demo-1.1.0.report.json"
    shutil.copyfile(source, tmp_path / "report.json")
    report = json.loads(source.read_text(encoding="utf-8"))
    expected_md, expected_html = markdown.render_scan(report), html.render_scan(report)
    (tmp_path / "report.md").write_text("stale", encoding="utf-8")
    assert cli.main(["report", str(tmp_path)]) == cli.EXIT_OK
    assert (tmp_path / "report.md").read_text(encoding="utf-8") == expected_md
    assert (tmp_path / "report.html").read_text(encoding="utf-8") == expected_html
    assert "report.html" in capsys.readouterr().out


def test_report_command_rerenders_comparison_without_running_scan(tmp_path):
    """T-P6-10"""
    source = next(REPORTS.glob("C1-*.comparison.json"))
    shutil.copyfile(source, tmp_path / "comparison.json")
    assert cli.main(["report", str(tmp_path), "--format", "md"]) == cli.EXIT_OK
    assert (tmp_path / "comparison.md").is_file()
    assert not (tmp_path / "comparison.html").exists()


def test_invalid_format_is_a_usage_error(tmp_path, capsys):
    """T-P6-10"""
    assert cli.main(["report", str(tmp_path), "--format", "pdf"]) == cli.EXIT_USAGE
    assert "invalid --format" in capsys.readouterr().err
