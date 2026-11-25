from __future__ import annotations

from pathlib import Path

from packagescope import config
from packagescope.sandbox import runner

RUN_ID = "20261125T101500Z-datefmt-demo-1.1.0-a3f9"


def _args(run_dir: Path) -> list[str]:
    return runner.sandbox_args(
        RUN_ID, run_dir, phases=["install", "use"], install_timeout_s=90, use_timeout_s=30
    )


def _pairs(args: list[str], flag: str) -> list[str]:
    return [args[i + 1] for i, a in enumerate(args) if a == flag]


def test_sandbox_args_have_isolation_and_limits(tmp_path: Path) -> None:
    """T-P1-04"""
    args = _args(tmp_path / "run dir")
    assert args[0] == "run"
    assert "--rm" in args
    assert "--init" in args
    assert _pairs(args, "--network") == [config.SANDBOX_NETWORK]
    assert _pairs(args, "--cap-drop") == ["ALL"]
    assert "no-new-privileges" in _pairs(args, "--security-opt")
    assert _pairs(args, "--memory") == ["512m"]
    assert _pairs(args, "--memory-swap") == ["512m"]
    assert _pairs(args, "--cpus") == ["1"]
    assert _pairs(args, "--pids-limit") == ["256"]
    assert args[-1] == config.SANDBOX_IMAGE
    assert _pairs(args, "--name") == [f"packagescope-sbx-{RUN_ID}"]


def test_sandbox_args_have_exactly_two_mounts(tmp_path: Path) -> None:
    """T-P1-04"""
    run_dir = tmp_path / "Semester 7" / "run"
    mounts = _pairs(_args(run_dir), "-v")
    resolved = run_dir.resolve()
    assert mounts == [f"{resolved / 'input'}:/input:ro", f"{resolved / 'raw'}:/out"]
    assert not any(a.startswith(("--mount", "--volume")) for a in _args(run_dir))


def test_sandbox_args_have_no_dangerous_flags(tmp_path: Path) -> None:
    """T-P1-04"""
    args = _args(tmp_path)
    joined = " ".join(args)
    assert "--privileged" not in args
    assert "docker.sock" not in joined
    assert "host" not in _pairs(args, "--network")
    assert "bridge" not in _pairs(args, "--network")
    assert "--cap-add" not in args
    assert "seccomp=unconfined" not in joined
    assert not any(a.startswith("PACKAGESCOPE_CANARY") for a in args)


def test_sandbox_env_carries_phases_and_timeouts(tmp_path: Path) -> None:
    env = _pairs(_args(tmp_path), "-e")
    assert env == ["PS_PHASES=install,use", "PS_INSTALL_TIMEOUT=90", "PS_USE_TIMEOUT=30"]


def test_collector_args_are_hardened_and_never_get_ptrace_fallback(tmp_path: Path) -> None:
    args = runner.collector_args(RUN_ID, tmp_path)
    assert _pairs(args, "--network-alias") == ["collector"]
    assert _pairs(args, "--cap-drop") == ["ALL"]
    assert "no-new-privileges" in _pairs(args, "--security-opt")
    assert _pairs(args, "-v") == [f"{tmp_path.resolve() / 'raw' / 'collector'}:/out"]
    assert "--cap-add" not in args
    assert "seccomp=unconfined" not in " ".join(args)


def test_watchdog_is_sum_of_timeouts_plus_margin() -> None:
    options = runner.RunOptions(install_timeout_s=90, use_timeout_s=30)
    assert options.watchdog_s == 180


def test_run_id_and_canary_format() -> None:
    from packagescope.catalog import Target

    target = Target("datefmt-demo", "1.1.0", "controlled", False, "x.tgz")
    run_id = runner.new_run_id(target)
    assert run_id.split("-", 1)[1].startswith("datefmt-demo-1.1.0-")
    assert len(run_id.rsplit("-", 1)[1]) == 4
    canary = runner.make_canary(run_id)
    assert canary.startswith(f"PSCANARY-{run_id}-")
    assert len(canary.rsplit("-", 1)[1]) == 16
    assert runner.make_canary(run_id) != canary


def test_phase_exit_code_reads_harness_files(tmp_path: Path) -> None:
    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / "install.exit").write_text("124\n", encoding="utf-8")
    assert runner.phase_exit_code(tmp_path, "install") == 124
    assert runner.phase_exit_code(tmp_path, "use") is None
