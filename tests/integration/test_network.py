from __future__ import annotations

import pytest

from packagescope import config
from packagescope.cli import EXIT_OK, main
from packagescope.sandbox.docker import DockerClient

pytestmark = pytest.mark.docker


def test_env_up_creates_internal_network_and_is_idempotent() -> None:
    """T-P1-13"""
    assert main(["env", "up"]) == EXIT_OK
    assert main(["env", "up"]) == EXIT_OK
    network = DockerClient().network_inspect(config.SANDBOX_NETWORK)
    assert network is not None
    assert network["Internal"] is True


def test_env_up_recreates_network_after_down() -> None:
    """T-P8-06"""
    assert main(["env", "down"]) == EXIT_OK
    assert main(["env", "up"]) == EXIT_OK
    network = DockerClient().network_inspect(config.SANDBOX_NETWORK)
    assert network is not None
    assert network["Internal"] is True


def test_env_status_and_doctor_pass(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["env", "up"]) == EXIT_OK
    assert main(["env", "status"]) == EXIT_OK
    assert "internal" in capsys.readouterr().out
    assert main(["doctor"]) == EXIT_OK
    out = capsys.readouterr().out
    assert "[PASS] strace works in sandbox" in out
    assert "[FAIL]" not in out
