"""JSON builders remain stable for a fixed scan input."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.report.builder import build_scan_report
from packagescope.sandbox import runner
from tests.fake_docker import FakeDocker


def test_scan_report_builder_is_byte_identical_for_same_inputs(
    tmp_repo: Path, tmp_path: Path
) -> None:
    """T-P6-11"""
    cat = load_catalog(tmp_repo)
    build_controlled(tmp_repo, cat)
    result = runner.run_scan(
        tmp_repo,
        cat.resolve("datefmt-demo@1.1.0"),
        runner.RunOptions(out_dir=tmp_path),
        FakeDocker("1.1.0"),
    )
    assert result.assessment is not None
    report = result.report
    assert report is not None
    when = datetime(2026, 11, 26, tzinfo=UTC)
    opts = {"registry": False, "timing": report["timing"], "generated_at": when}
    first = build_scan_report(result.manifest, result.assessment, **opts)
    second = build_scan_report(result.manifest, result.assessment, **opts)
    assert json.dumps(first, ensure_ascii=False, indent=2, sort_keys=True) == json.dumps(
        second, ensure_ascii=False, indent=2, sort_keys=True
    )
