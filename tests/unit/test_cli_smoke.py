from __future__ import annotations

import subprocess
import sys

import pytest

from packagescope import __version__
from packagescope.cli import EXIT_ENVIRONMENT, EXIT_OK, EXIT_USAGE, PLANNED_PHASE, main

SUBCOMMANDS = ["doctor", "env", "prep", "list", "scan", "compare", "report", "advisory", "evaluate"]

STUB_ARGV = {
    "doctor": ["doctor"],
    "env": ["env", "status"],
    "prep": ["prep", "--targets-only"],
    "list": ["list"],
    "scan": ["scan", "datefmt-demo@1.0.0"],
    "compare": ["compare", "datefmt-demo@1.0.0", "datefmt-demo@1.1.0"],
    "report": ["report", "runs/x"],
    "advisory": ["advisory", "lodash@4.17.20"],
    "evaluate": ["evaluate", "--runs", "1"],
}


def test_version_prints_package_version(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--version"]) == EXIT_OK
    assert capsys.readouterr().out.strip() == f"packagescope {__version__}"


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


def test_planned_phase_covers_every_subcommand() -> None:
    assert sorted(PLANNED_PHASE) == sorted(SUBCOMMANDS)


@pytest.mark.parametrize("command", SUBCOMMANDS)
def test_stub_returns_4_and_names_phase(command: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(STUB_ARGV[command]) == EXIT_ENVIRONMENT
    err = capsys.readouterr().err
    assert f"{command}: not implemented yet (planned in Phase {PLANNED_PHASE[command]})" in err


def test_scan_stub_is_planned_in_phase_3(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["scan", "x@1.0.0"]) == EXIT_ENVIRONMENT
    assert "planned in Phase 3" in capsys.readouterr().err


def test_no_command_is_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == EXIT_USAGE
    assert "usage:" in capsys.readouterr().err


@pytest.mark.parametrize(
    "argv",
    [
        ["scan"],
        ["scan", "x@1.0.0", "--runs", "0"],
        ["scan", "x@1.0.0", "--install-timeout", "abc"],
        ["scan", "x@1.0.0", "--fail-on-advisories", "severe"],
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
