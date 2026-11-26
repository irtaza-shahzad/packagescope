"""Evaluation orchestration never edits frozen inputs or overlaps scans."""

from __future__ import annotations

import json
from pathlib import Path

from packagescope.evaluation import runner as evaluation
from packagescope.sandbox.runner import RunResult
from tests.support import REPO_ROOT

REPORTS = REPO_ROOT / "tests" / "fixtures" / "reports"


def _fixture(spec: str) -> dict:
    version = spec.rsplit("@", 1)[1]
    scenario = {"1.0.0": "S1", "1.1.0": "S2"}[version]
    path = REPORTS / f"{scenario}-datefmt-demo-{version}.report.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_runner_reuses_each_repeats_scans_and_preserves_frozen_files(tmp_path: Path):
    """T-P7-08"""
    inputs = [REPO_ROOT / "evaluation" / name for name in ("scenarios.json", "ground_truth.json")]
    frozen = [path.read_bytes() for path in inputs]
    config, _ = evaluation.load_inputs(REPO_ROOT)
    scenarios = evaluation.select_scenarios(config, "S1,S2,C1")
    calls = []

    def fake_scan(repo_root, target, options, client):
        assert repo_root == REPO_ROOT
        assert client is None
        calls.append((target.spec, options.repeat_index))
        scan_dir = tmp_path / "raw" / str(options.repeat_index) / target.version
        scan_dir.mkdir(parents=True)
        report = _fixture(target.spec)
        return RunResult(report["run_id"], scan_dir, {"policy": {"sha256": "fixed"}}, report=report)

    results = evaluation.execute(
        REPO_ROOT, scenarios, 2, tmp_path / "results", work_dir=tmp_path / "raw", scan_fn=fake_scan
    )
    assert calls == [
        ("datefmt-demo@1.0.0", 1),
        ("datefmt-demo@1.1.0", 1),
        ("datefmt-demo@1.0.0", 2),
        ("datefmt-demo@1.1.0", 2),
    ]
    assert len(results) == 6
    assert [path.read_bytes() for path in inputs] == frozen
    assert (tmp_path / "results" / "scenarios" / "C1" / "repeat-2" / "comparison.json").is_file()


def test_selected_comparison_scans_its_missing_sides_once(tmp_path: Path):
    """T-P7-08"""
    config, _ = evaluation.load_inputs(REPO_ROOT)
    scenarios = evaluation.select_scenarios(config, "C1")
    calls = []

    def fake_scan(repo_root, target, options, client):
        calls.append(target.spec)
        scan_dir = tmp_path / target.version
        scan_dir.mkdir(exist_ok=True)
        report = _fixture(target.spec)
        return RunResult(report["run_id"], scan_dir, {"policy": {"sha256": "fixed"}}, report=report)

    results = evaluation.execute(
        REPO_ROOT, scenarios, 1, tmp_path / "results", work_dir=tmp_path, scan_fn=fake_scan
    )
    assert calls == ["datefmt-demo@1.0.0", "datefmt-demo@1.1.0"]
    assert len(results) == 1
    assert results[0].scenario_id == "C1"


def test_invalid_selection_does_not_run_anything():
    """T-P7-08"""
    config, _ = evaluation.load_inputs(REPO_ROOT)
    for value in ("S1,S1", "unknown", "", "S1,"):
        try:
            evaluation.select_scenarios(config, value)
        except evaluation.EvaluationError:
            continue
        raise AssertionError(f"accepted invalid scenario selection: {value}")
