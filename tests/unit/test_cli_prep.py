from __future__ import annotations

from pathlib import Path

import pytest

from packagescope.cli import EXIT_ENVIRONMENT, EXIT_OK, main


def test_prep_targets_only_builds_and_is_idempotent(
    tmp_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--repo-root", str(tmp_repo), "prep", "--targets-only"]) == EXIT_OK
    out = capsys.readouterr().out
    assert "targets/dist/datefmt-demo-1.1.0.tgz" in out
    assert "updated" in out
    first = (tmp_repo / "targets" / "dist" / "datefmt-demo-1.1.0.tgz").read_bytes()

    assert main(["--repo-root", str(tmp_repo), "prep", "--targets-only"]) == EXIT_OK
    assert "unchanged" in capsys.readouterr().out
    assert (tmp_repo / "targets" / "dist" / "datefmt-demo-1.1.0.tgz").read_bytes() == first


def test_prep_can_skip_network_steps(tmp_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert (
        main(["--repo-root", str(tmp_repo), "prep", "--skip-vendor", "--skip-advisories"])
        == EXIT_OK
    )
    assert "targets/dist/datefmt-demo-1.1.0.tgz" in capsys.readouterr().out


def test_bad_repo_root_is_environment_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--repo-root", str(tmp_path), "prep"]) == EXIT_ENVIRONMENT
    assert "not a PackageScope repository" in capsys.readouterr().err
