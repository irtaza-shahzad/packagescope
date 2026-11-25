"""Recorded comparison.json fixtures for C1-C3 and a self-compare (Phase 4, P4.8)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from packagescope.analysis import compare as cmp
from packagescope.report import console
from tests.support import REPO_ROOT

REPORTS = REPO_ROOT / "tests" / "fixtures" / "reports"
GROUND_TRUTH = {
    "file:read:/home/sandbox/.aws/credentials",
    "process:exec:/usr/bin/uname",
    "network:connect:203.0.113.10:80",
    "network:connect:dns-resolver:53",
    "network:connect:collector:8080",
}
HEADLINES = {
    "C1-datefmt-demo-1.0.0-to-1.1.0": (
        "1.1.0 introduces 6 new install-time actions, including 3 high-severity findings."
    ),
    "C2-datefmt-demo-1.0.0-to-1.2.0": (
        "1.2.0 introduces 5 new use-time actions, including 3 high-severity findings; "
        "installation behaviour is unchanged."
    ),
    "C3-datefmt-demo-1.1.0-to-1.2.0": (
        "5 actions moved from installation to use; 1 action no longer observed."
    ),
    "self-datefmt-demo-1.0.0-to-1.0.0": "No differences in observed actions.",
}


def load(name: str) -> dict:
    return json.loads((REPORTS / f"{name}.comparison.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", sorted(HEADLINES))
def test_comparison_fixture_headlines_and_summary(name: str):
    """T-P4-10"""
    comparison = load(name)
    assert comparison["headline"] == HEADLINES[name]
    assert comparison["comparison_status"] == "conclusive"
    assert comparison["warnings"] == []
    lines = console.compare_summary(comparison, "comparison.json")
    assert all(line.isascii() for line in lines)


def test_c1_c2_c3_fixtures_meet_ground_truth():
    """T-P4-05..07 (recorded runs)"""
    c1, c2, c3 = (load(n) for n in sorted(HEADLINES)[:3])
    added = {a["signature"]: a["new_phases"] for a in c1["changes"]["added"]}
    assert all(added[s] == ["install"] for s in GROUND_TRUTH)
    assert c1["exit_code"] == 1
    assert c1["lifecycle_scripts"] == {"old": [], "new": ["postinstall"]}
    added = {a["signature"]: a["new_phases"] for a in c2["changes"]["added"]}
    assert all(added[s] == ["use"] for s in GROUND_TRUTH)
    assert not [f for f in c2["findings_delta"]["new"] if f["phase"] == "install"]
    moved = {c["signature"]: c for c in c3["changes"]["phase_changed"]}
    assert all(
        (moved[s]["old_phases"], moved[s]["new_phases"]) == (["install"], ["use"])
        for s in GROUND_TRUTH
    )
    assert load("self-datefmt-demo-1.0.0-to-1.0.0")["exit_code"] == 0


def test_c1_is_reproducible_from_the_scan_fixtures(tmp_path: Path):
    """NFR-REP-02: C1 was recorded from the S1 and S2 fixture runs."""
    recorded = load("C1-datefmt-demo-1.0.0-to-1.1.0")
    sides = []
    for side, name in (("old", "S1-datefmt-demo-1.0.0"), ("new", "S2-datefmt-demo-1.1.0")):
        report = json.loads((REPORTS / f"{name}.report.json").read_text(encoding="utf-8"))
        assert recorded[side]["run_dir"].endswith(report["run_id"])
        sides.append(cmp.ScanResult(tmp_path / name, report, {"policy": {}}))
    again = cmp.compare_scans(*sides)
    for key in ("changes", "findings_delta", "verdict_change", "headline", "exit_code"):
        assert again[key] == recorded[key], key
