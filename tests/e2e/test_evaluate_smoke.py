"""One-repeat evaluation smoke test through the real sandbox."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from packagescope.cli import main
from tests.support import REPO_ROOT

pytestmark = pytest.mark.docker


def test_evaluate_writes_reviewable_outputs(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    """T-P7-06"""
    out = tmp_path / "evaluation"
    result = main(
        [
            "--repo-root",
            str(REPO_ROOT),
            "evaluate",
            "--runs",
            "1",
            "--scenarios",
            "S1,S2",
            "--out",
            str(out),
        ]
    )
    assert result in (0, 1)
    metrics = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    assert set(metrics["scenarios"]) == {"S1", "S2"}
    assert set(metrics["totals"]) >= {"detection_rate", "false_alarms_benign", "consistency"}
    assert (out / "scenarios" / "S2" / "repeat-1" / "report.json").is_file()
    summary = (out / "summary.md").read_text(encoding="utf-8")
    assert "## Detection" in summary and "## Target checks" in summary
    assert "Expected findings | Observed findings" in summary
    assert "metric | value" in capsys.readouterr().out
    with (out / "runs.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert [row["scenario"] for row in rows] == ["S1", "S2"]
    assert all(row["signature_hash"] for row in rows)
