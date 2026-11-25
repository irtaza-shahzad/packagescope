"""Host watchdog: a hung sandbox is killed, cleaned up and never reported clean (P3.3)."""

from __future__ import annotations

from pathlib import Path

from packagescope import config
from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from tests.fake_docker import FakeDocker


def test_watchdog_kills_cleans_up_and_marks_incomplete(tmp_repo: Path, tmp_path: Path):
    """T-P3-15"""
    build_controlled(tmp_repo, load_catalog(tmp_repo))
    target = load_catalog(tmp_repo).resolve("datefmt-demo@1.0.0")
    fake = FakeDocker("1.0.0", watchdog_timeout=True)
    result = runner.run_scan(tmp_repo, target, runner.RunOptions(out_dir=tmp_path), fake)

    sandbox = f"{config.CONTAINER_PREFIX}sbx-{result.run_id}"
    collector = f"{config.CONTAINER_PREFIX}col-{result.run_id}"
    assert fake.killed == [sandbox]
    assert {sandbox, collector} <= set(fake.removed)
    assert result.manifest["watchdog_fired"] is True
    assert result.manifest["sandbox_exit_code"] is None

    report = result.report
    assert report is not None
    assert report["completeness"] == "incomplete"
    assert report["verdict"] == "INCONCLUSIVE"
    assert report["exit_code"] == 3
    statuses = {p["phase"]: p["status"] for p in report["phases"]}
    assert statuses == {"install": "timed_out", "use": "not_run"}
    reasons = report["incompleteness_reasons"]
    assert "install_timed_out" in reasons
    assert "watchdog_fired" in reasons
    assert "harness_incomplete" in reasons
