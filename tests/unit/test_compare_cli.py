"""``packagescope compare`` with reused run dirs, without Docker (FR-CMP-05)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from packagescope import cli
from tests.support import REPO_ROOT

REPORTS = REPO_ROOT / "tests" / "fixtures" / "reports"


def run_dir(tmp_path: Path, scenario: str) -> Path:
    target = tmp_path / scenario
    target.mkdir()
    shutil.copyfile(REPORTS / f"{scenario}.report.json", target / "report.json")
    (target / "manifest.json").write_text(
        json.dumps({"policy": {"sha256": "fixture"}}), encoding="utf-8"
    )
    return target


@pytest.fixture
def dirs(tmp_path: Path) -> dict[str, Path]:
    return {
        "1.0.0": run_dir(tmp_path, "S1-datefmt-demo-1.0.0"),
        "1.1.0": run_dir(tmp_path, "S2-datefmt-demo-1.1.0"),
        "1.3.0": run_dir(tmp_path, "S4-datefmt-demo-1.3.0"),
    }


def test_reused_run_dirs_write_comparison_and_summary(tmp_repo, tmp_path, dirs, capsys):
    """T-P4-09"""
    out = tmp_path / "out"
    code = cli.main(
        [
            "--repo-root",
            str(tmp_repo),
            "compare",
            "datefmt-demo@1.0.0",
            "datefmt-demo@1.1.0",
            "--old-run",
            str(dirs["1.0.0"]),
            "--new-run",
            str(dirs["1.1.0"]),
            "--out",
            str(out),
        ]
    )
    text = capsys.readouterr().out
    assert code == cli.EXIT_REVIEW_REQUIRED
    (written,) = out.glob("compare-*-datefmt-demo-1.0.0-to-1.1.0/comparison.json")
    comparison = json.loads(written.read_text(encoding="utf-8"))
    assert comparison["report_type"] == "comparison"
    assert comparison["exit_code"] == 1
    assert "PackageScope compare: datefmt-demo 1.0.0 -> 1.1.0" in text
    assert "Verdict:      NO_VIOLATIONS_OBSERVED -> REVIEW_REQUIRED" in text
    assert "Headline:     1.1.0 introduces" in text
    assert "Advisories:   UNAVAILABLE for one or both versions; delta unknown" in text
    assert "comparison.html" in text
    assert written.with_suffix(".html").is_file()
    assert written.with_suffix(".md").is_file()
    assert text.isascii()


def test_reused_incomplete_run_is_inconclusive(tmp_repo, tmp_path, dirs, capsys):
    """T-P4-09 / T-P4-04"""
    code = cli.main(
        [
            "-q",
            "--repo-root",
            str(tmp_repo),
            "compare",
            "datefmt-demo@1.0.0",
            "datefmt-demo@1.3.0",
            "--old-run",
            str(dirs["1.0.0"]),
            "--new-run",
            str(dirs["1.3.0"]),
            "--out",
            str(tmp_path / "out"),
        ]
    )
    (line,) = capsys.readouterr().out.splitlines()
    assert code == cli.EXIT_INCONCLUSIVE
    assert line.startswith("INCONCLUSIVE datefmt-demo 1.0.0 -> 1.3.0 added=0")


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("datefmt-demo@1.0.0", "other@1.1.0", "same package"),
        ("datefmt-demo@1.0", "datefmt-demo@1.1.0", "invalid package spec"),
    ],
)
def test_mismatched_or_invalid_specs_exit_2(tmp_repo, old, new, message, capsys):
    """T-P4-09"""
    code = cli.main(["--repo-root", str(tmp_repo), "compare", old, new])
    assert code == cli.EXIT_USAGE
    assert message in capsys.readouterr().err


def test_run_dir_must_hold_the_named_version(tmp_repo, tmp_path, dirs, capsys):
    """T-P4-09"""
    code = cli.main(
        [
            "--repo-root",
            str(tmp_repo),
            "compare",
            "datefmt-demo@1.0.0",
            "datefmt-demo@1.2.0",
            "--old-run",
            str(dirs["1.0.0"]),
            "--new-run",
            str(dirs["1.1.0"]),
        ]
    )
    assert code == cli.EXIT_USAGE
    assert "not datefmt-demo@1.2.0" in capsys.readouterr().err
    empty = tmp_path / "empty"
    empty.mkdir()
    code = cli.main(
        [
            "--repo-root",
            str(tmp_repo),
            "compare",
            "datefmt-demo@1.0.0",
            "datefmt-demo@1.1.0",
            "--old-run",
            str(empty),
            "--new-run",
            str(dirs["1.1.0"]),
        ]
    )
    assert code == cli.EXIT_USAGE
    assert "not a scan run directory" in capsys.readouterr().err


def test_compare_rejects_runs_option(tmp_repo, capsys):
    """T-P4-09"""
    code = cli.main(
        [
            "--repo-root",
            str(tmp_repo),
            "compare",
            "datefmt-demo@1.0.0",
            "datefmt-demo@1.1.0",
            "--runs",
            "3",
        ]
    )
    assert code == cli.EXIT_USAGE
    assert "scan --runs" in capsys.readouterr().err
