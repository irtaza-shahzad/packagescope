from __future__ import annotations

from pathlib import Path

import pytest

from packagescope import config
from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from packagescope.sandbox.docker import DockerClient

pytestmark = pytest.mark.docker

REPO_ROOT = Path(__file__).resolve().parents[2]


def _leftovers() -> list[str]:
    return DockerClient().list_containers(config.CONTAINER_PREFIX)


def test_no_containers_remain_after_scan(tmp_path: Path) -> None:
    """T-P1-14"""
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    target = load_catalog(REPO_ROOT).resolve("datefmt-demo@1.0.0")
    result = runner.run_scan(
        REPO_ROOT, target, runner.RunOptions(phases=["install"], out_dir=tmp_path)
    )
    assert result.manifest["sandbox_exit_code"] == 0
    assert b"\r" not in (result.run_dir / "manifest.json").read_bytes()
    assert _leftovers() == []


def test_no_containers_remain_after_failed_sandbox(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """T-P1-14: the tarball copy is removed before the sandbox starts, so npm install fails."""
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    target = load_catalog(REPO_ROOT).resolve("datefmt-demo@1.0.0")
    original = runner.prepare_run_dir

    def broken_prepare(*args: object, **kwargs: object) -> tuple[Path, Path | None]:
        run_dir, usage = original(*args, **kwargs)  # type: ignore[arg-type]
        (run_dir / "input" / "package.tgz").unlink()
        return run_dir, usage

    monkeypatch.setattr(runner, "prepare_run_dir", broken_prepare)
    result = runner.run_scan(REPO_ROOT, target, runner.RunOptions(out_dir=tmp_path))
    assert runner.phase_exit_code(result.run_dir, "install") not in (None, 0)
    assert runner.phase_exit_code(result.run_dir, "use") is None
    assert "use_skipped_install_failed" in (result.run_dir / "raw" / "phases.log").read_text(
        encoding="utf-8"
    )
    assert _leftovers() == []


def test_no_containers_remain_after_use_timeout(tmp_path: Path) -> None:
    """T-P3-16: S4 (hanging use phase stopped by the in-container timeout)."""
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    target = load_catalog(REPO_ROOT).resolve("datefmt-demo@1.3.0")
    result = runner.run_scan(
        REPO_ROOT, target, runner.RunOptions(out_dir=tmp_path, use_timeout_s=5)
    )
    assert result.report is not None
    assert result.report["incompleteness_reasons"] == ["use_timed_out"]
    assert _leftovers() == []


def test_no_containers_remain_after_watchdog_kill(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """T-P3-16: the host watchdog fires before the in-container timeout and kills the sandbox."""
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    target = load_catalog(REPO_ROOT).resolve("datefmt-demo@1.3.0")
    monkeypatch.setattr(runner.RunOptions, "watchdog_s", property(lambda self: 12))
    result = runner.run_scan(REPO_ROOT, target, runner.RunOptions(out_dir=tmp_path))
    assert result.manifest["watchdog_fired"] is True
    assert result.report is not None
    assert result.report["verdict"] == "INCONCLUSIVE"
    assert "watchdog_fired" in result.report["incompleteness_reasons"]
    assert _leftovers() == []


def test_no_containers_remain_when_runner_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """T-P1-14: an exception after the collector started still cleans up."""
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    target = load_catalog(REPO_ROOT).resolve("datefmt-demo@1.0.0")

    def explode(*args: object, **kwargs: object) -> None:
        raise RuntimeError("injected failure")

    monkeypatch.setattr(DockerClient, "run", explode)
    with pytest.raises(RuntimeError, match="injected failure"):
        runner.run_scan(REPO_ROOT, target, runner.RunOptions(out_dir=tmp_path))
    assert _leftovers() == []
