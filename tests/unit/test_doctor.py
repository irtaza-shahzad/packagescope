from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from packagescope import config
from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import doctor
from packagescope.sandbox.docker import DAEMON_DOWN_MESSAGE, DockerUnavailableError


class FakeDocker:
    def __init__(
        self,
        *,
        daemon_up: bool = True,
        image: str | None = "sha256:" + "a" * 64,
        network: dict[str, Any] | None = None,
        strace_rc: int = 0,
    ) -> None:
        self.daemon_up = daemon_up
        self.image = image
        self.network = {"Internal": True} if network is None else network
        self.strace_rc = strace_rc
        self.runs: list[list[str]] = []

    def client_version(self) -> str:
        return "29.5.3"

    def server_version(self) -> str:
        if not self.daemon_up:
            raise DockerUnavailableError(DAEMON_DOWN_MESSAGE)
        return "29.5.3"

    def image_id(self, tag: str) -> str | None:
        return self.image

    def network_inspect(self, name: str) -> dict[str, Any] | None:
        return self.network or None

    def run(self, args: list[str], *, timeout: float, input_text: str | None = None) -> Any:
        self.runs.append(args)
        return subprocess.CompletedProcess(args, self.strace_rc, "", "ptrace: denied\n")


def _statuses(checks: list[doctor.Check]) -> dict[str, str]:
    return {c.message: c.status for c in checks}


def test_daemon_down_fails_with_remediation(tmp_repo: Path) -> None:
    """T-P1-10"""
    checks = doctor.run_checks(FakeDocker(daemon_up=False), tmp_repo)  # type: ignore[arg-type]
    fails = [c for c in checks if c.status == doctor.FAIL]
    assert any("start Docker Desktop" in c.message for c in fails)
    assert doctor.exit_code(checks) == 4


def test_all_good_exits_0(tmp_repo: Path) -> None:
    """T-P1-10"""
    build_controlled(tmp_repo, load_catalog(tmp_repo))
    fake = FakeDocker()
    checks = doctor.run_checks(fake, tmp_repo)  # type: ignore[arg-type]
    assert doctor.exit_code(checks) == 0
    assert not [c for c in checks if c.status == doctor.FAIL]
    assert any("controlled tarballs present and match lock (4)" in c.message for c in checks)
    probe = fake.runs[0]
    assert "--cap-drop" in probe
    assert probe[probe.index("--network") + 1] == config.SANDBOX_NETWORK


def test_unprepared_targets_only_warn(tmp_repo: Path) -> None:
    checks = doctor.run_checks(FakeDocker(), tmp_repo)  # type: ignore[arg-type]
    warn = [c.message for c in checks if c.status == doctor.WARN]
    assert any("not prepared yet" in m and "prep --targets-only" in m for m in warn)
    assert doctor.exit_code(checks) == 0


def test_missing_image_and_strace_failure_fail(tmp_repo: Path) -> None:
    checks = doctor.run_checks(FakeDocker(image=None), tmp_repo)  # type: ignore[arg-type]
    assert any("env build" in c.message and c.status == doctor.FAIL for c in checks)
    checks = doctor.run_checks(FakeDocker(strace_rc=1), tmp_repo)  # type: ignore[arg-type]
    assert any("strace failed" in c.message and c.status == doctor.FAIL for c in checks)


def test_non_internal_network_fails(tmp_repo: Path) -> None:
    fake = FakeDocker(network={"Internal": False})
    checks = doctor.run_checks(fake, tmp_repo)  # type: ignore[arg-type]
    assert any("not internal" in c.message and c.status == doctor.FAIL for c in checks)


def test_missing_network_warns_and_probe_uses_no_network(tmp_repo: Path) -> None:
    fake = FakeDocker(network={})
    checks = doctor.run_checks(fake, tmp_repo)  # type: ignore[arg-type]
    assert any("env up" in c.message and c.status == doctor.WARN for c in checks)
    assert fake.runs[0][fake.runs[0].index("--network") + 1] == "none"


def test_tampered_tarball_fails(tmp_repo: Path) -> None:
    build_controlled(tmp_repo, load_catalog(tmp_repo))
    (tmp_repo / "targets" / "dist" / "datefmt-demo-1.0.0.tgz").write_bytes(b"x")
    checks = doctor.run_checks(FakeDocker(), tmp_repo)  # type: ignore[arg-type]
    assert any("hash mismatch" in c.message and c.status == doctor.FAIL for c in checks)


def test_output_lines_are_ascii(tmp_repo: Path) -> None:
    for check in doctor.run_checks(FakeDocker(), tmp_repo):  # type: ignore[arg-type]
        assert check.line().isascii()
        assert check.line().startswith(("[PASS] ", "[WARN] ", "[FAIL] "))


def test_without_repo_root_target_checks_are_skipped() -> None:
    checks = doctor.run_checks(FakeDocker(), None)  # type: ignore[arg-type]
    assert any("target checks skipped" in c.message for c in checks)
