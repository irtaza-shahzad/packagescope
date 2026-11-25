"""Proposal scenarios S1-S4 (+ S4b) through the real sandbox (Phase 3 exit gate)."""

from __future__ import annotations

import pytest

from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from tests.support import REPO_ROOT

pytestmark = pytest.mark.docker

GROUND_TRUTH = {
    ("PS-R1", "/home/sandbox/.aws/credentials"),
    ("PS-R2", "203.0.113.10:80"),
    ("PS-R2", "dns-resolver:53"),
    ("PS-R2", "collector:8080"),
    ("PS-R3", "/usr/bin/uname"),
    ("PS-R4", "collector:8080"),
}
OPTIONAL = {("PS-R5", "/home/sandbox/.aws/credentials")}


@pytest.fixture(scope="module")
def out(tmp_path_factory: pytest.TempPathFactory):
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    return tmp_path_factory.mktemp("scenarios")


def scan(spec: str, out, **options) -> dict:
    target = load_catalog(REPO_ROOT).resolve(spec)
    result = runner.run_scan(REPO_ROOT, target, runner.RunOptions(out_dir=out, **options))
    assert result.report is not None
    return result.report


def keys(report: dict, phase: str) -> set[tuple[str, str]]:
    return {(f["rule_id"], f["target"]) for f in report["findings"] if f["phase"] == phase}


def assert_ground_truth(report: dict, phase: str, other: str) -> None:
    found = keys(report, phase)
    assert found >= GROUND_TRUTH
    assert found <= GROUND_TRUTH | OPTIONAL
    assert keys(report, other) == set()
    r4 = next(f for f in report["findings"] if f["rule_id"] == "PS-R4")
    assert r4["extra"]["canary_delivered"] is True
    assert all(f["evidence"] for f in report["findings"])


def test_s1(out):
    """T-P3-10"""
    report = scan("datefmt-demo@1.0.0", out)
    assert report["verdict"] == "NO_VIOLATIONS_OBSERVED"
    assert report["completeness"] == "complete"
    assert report["exit_code"] == 0
    assert report["findings"] == []
    assert report["network"]["collector_available"] is True


def test_s2(out):
    """T-P3-11"""
    report = scan("datefmt-demo@1.1.0", out)
    assert report["verdict"] == "REVIEW_REQUIRED"
    assert report["completeness"] == "complete"
    assert report["exit_code"] == 1
    assert_ground_truth(report, "install", "use")


def test_s3(out):
    """T-P3-12"""
    report = scan("datefmt-demo@1.2.0", out)
    assert report["verdict"] == "REVIEW_REQUIRED"
    assert report["completeness"] == "complete"
    assert_ground_truth(report, "use", "install")


def test_s4(out):
    """T-P3-13"""
    report = scan("datefmt-demo@1.3.0", out, use_timeout_s=10)
    assert report["verdict"] == "INCONCLUSIVE"
    assert report["incompleteness_reasons"] == ["use_timed_out"]
    assert report["exit_code"] == 3
    assert {p["phase"]: p["status"] for p in report["phases"]} == {
        "install": "completed",
        "use": "timed_out",
    }


def test_s4b(out):
    """T-P3-20"""
    crash = REPO_ROOT / "targets" / "usage" / "failure-crash.js"
    report = scan("datefmt-demo@1.0.0", out, usage_override=crash)
    assert report["verdict"] == "INCONCLUSIVE"
    assert report["incompleteness_reasons"] == ["use_failed"]
    assert report["exit_code"] == 3
