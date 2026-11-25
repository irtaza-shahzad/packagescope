"""Real vendored packages remain behaviourally unremarkable in the sandbox."""

from __future__ import annotations

import pytest

from packagescope.catalog import load_catalog
from packagescope.sandbox import runner
from tests.support import REPO_ROOT

pytestmark = pytest.mark.docker


@pytest.mark.parametrize(
    "spec",
    ("lodash@4.17.20", "lodash@4.17.21", "minimist@1.2.5", "minimist@1.2.8"),
)
def test_real_package_scan_has_no_behavior_findings(spec: str, tmp_path) -> None:
    """T-P5-09"""
    target = load_catalog(REPO_ROOT).resolve(spec)
    report = runner.run_scan(REPO_ROOT, target, runner.RunOptions(out_dir=tmp_path)).report
    assert report is not None
    assert report["completeness"] == "complete"
    assert report["findings"] == []
    assert report["verdict"] == "NO_VIOLATIONS_OBSERVED"
    assert report["advisory"]["status"] == "available"
