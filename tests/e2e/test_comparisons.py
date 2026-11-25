"""Comparisons C1-C3 and a self-compare through the real sandbox (Phase 4 exit gate)."""

from __future__ import annotations

import pytest

from packagescope.analysis import compare as cmp
from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from tests.support import REPO_ROOT

pytestmark = pytest.mark.docker

GROUND_TRUTH = {
    "file:read:/home/sandbox/.aws/credentials",
    "process:exec:/usr/bin/uname",
    "network:connect:203.0.113.10:80",
    "network:connect:dns-resolver:53",
    "network:connect:collector:8080",
}


@pytest.fixture(scope="module")
def scans(tmp_path_factory: pytest.TempPathFactory) -> dict[str, cmp.ScanResult]:
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    cat = load_catalog(REPO_ROOT)
    out = tmp_path_factory.mktemp("compare-runs")
    results = {}
    for key, version in (
        ("1.0.0", "1.0.0"),
        ("1.0.0b", "1.0.0"),
        ("1.1.0", "1.1.0"),
        ("1.2.0", "1.2.0"),
    ):
        result = runner.run_scan(
            REPO_ROOT, cat.resolve(f"datefmt-demo@{version}"), runner.RunOptions(out_dir=out)
        )
        assert result.report is not None
        results[key] = cmp.ScanResult(result.run_dir, result.report, result.manifest)
    return results


def signatures(items: list[dict]) -> set[str]:
    return {item["signature"] for item in items}


def test_c1(scans):
    """T-P4-05"""
    result = cmp.compare_scans(scans["1.0.0"], scans["1.1.0"])
    assert result["comparison_status"] == "conclusive"
    added = {a["signature"]: a for a in result["changes"]["added"]}
    assert set(added) >= GROUND_TRUTH
    assert all(added[s]["new_phases"] == ["install"] for s in GROUND_TRUTH)
    assert result["verdict_change"] == {"from": "NO_VIOLATIONS_OBSERVED", "to": "REVIEW_REQUIRED"}
    assert result["exit_code"] == 1
    assert result["lifecycle_scripts"] == {"old": [], "new": ["postinstall"]}
    assert result["headline"].startswith("1.1.0 introduces ")


def test_c2(scans):
    """T-P4-06"""
    result = cmp.compare_scans(scans["1.0.0"], scans["1.2.0"])
    assert result["comparison_status"] == "conclusive"
    added = {a["signature"]: a for a in result["changes"]["added"]}
    assert set(added) >= GROUND_TRUTH
    assert all(a["new_phases"] == ["use"] for a in added.values())
    assert not [f for f in result["findings_delta"]["new"] if f["phase"] == "install"]
    assert result["verdict_change"] == {"from": "NO_VIOLATIONS_OBSERVED", "to": "REVIEW_REQUIRED"}
    assert result["headline"].endswith("installation behaviour is unchanged.")


def test_c3(scans):
    """T-P4-07"""
    result = cmp.compare_scans(scans["1.1.0"], scans["1.2.0"])
    assert result["comparison_status"] == "conclusive"
    moved = {c["signature"]: c for c in result["changes"]["phase_changed"]}
    assert set(moved) >= GROUND_TRUTH
    for signature in GROUND_TRUTH:
        assert moved[signature]["old_phases"] == ["install"]
        assert moved[signature]["new_phases"] == ["use"]
    assert not GROUND_TRUTH & signatures(result["changes"]["added"])
    assert not GROUND_TRUTH & signatures(result["changes"]["removed"])
    assert "moved from installation to use" in result["headline"]


def test_self_compare(scans):
    """T-P4-08"""
    result = cmp.compare_scans(scans["1.0.0"], scans["1.0.0b"])
    changes = result["changes"]
    assert changes["added"] == changes["removed"] == changes["phase_changed"] == []
    assert result["findings_delta"]["new"] == []
    assert result["headline"] == "No differences in observed actions."
    assert result["exit_code"] == 0
