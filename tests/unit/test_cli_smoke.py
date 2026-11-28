from __future__ import annotations

import subprocess
import sys
import tomllib

import pytest

from packagescope import __version__
from packagescope.cli import (
    EXIT_OK,
    EXIT_USAGE,
    HANDLERS,
    main,
)
from tests.support import REPO_ROOT

SUBCOMMANDS = ["doctor", "env", "prep", "list", "scan", "compare", "report", "advisory", "evaluate"]


def test_version_prints_package_version(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--version"]) == EXIT_OK
    assert capsys.readouterr().out.strip() == f"packagescope {__version__}"


def test_package_and_build_versions_match() -> None:
    project = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert project["project"]["version"] == __version__


def test_version_via_python_dash_m() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "packagescope", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == EXIT_OK
    assert result.stdout.strip() == f"packagescope {__version__}"


def test_help_lists_every_subcommand(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--help"]) == EXIT_OK
    out = capsys.readouterr().out
    for command in SUBCOMMANDS:
        assert command in out


def test_every_subcommand_has_a_handler() -> None:
    assert sorted(HANDLERS) == sorted(SUBCOMMANDS)


def test_no_command_is_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == EXIT_USAGE
    assert "usage:" in capsys.readouterr().err


@pytest.mark.parametrize(
    "argv",
    [
        ["scan"],
        ["scan", "x@1.0.0", "--runs", "0"],
        ["scan", "x@1.0.0", "--install-timeout", "abc"],
        ["scan", "x@1.0.0", "--fail-on-advisories", "high"],
        ["env"],
        ["compare", "x@1.0.0"],
        ["-v", "-q", "doctor"],
        ["no-such-command"],
    ],
)
def test_invalid_arguments_exit_2(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    assert main(argv) == EXIT_USAGE
    capsys.readouterr()


def test_output_is_ascii(capsys: pytest.CaptureFixture[str]) -> None:
    main(["--help"])
    main(["scan", "--help"])
    main(["compare", "--help"])
    captured = capsys.readouterr()
    assert (captured.out + captured.err).isascii()
