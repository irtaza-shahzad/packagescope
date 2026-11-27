from __future__ import annotations

import subprocess
from typing import Any

import pytest

from packagescope.sandbox import docker
from packagescope.sandbox.docker import (
    DockerClient,
    DockerError,
    DockerTimeoutError,
    DockerUnavailableError,
)

DAEMON_DOWN = (
    "failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; "
    "check if the path is correct and if the daemon is running"
)


class FakeRun:
    def __init__(self, returncode: int = 0, stdout: str = "", stderr: str = "") -> None:
        self.calls: list[dict[str, Any]] = []
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr

    def __call__(self, cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        self.calls.append({"cmd": cmd, **kwargs})
        return subprocess.CompletedProcess(cmd, self.returncode, self.stdout, self.stderr)


@pytest.fixture
def fake(monkeypatch: pytest.MonkeyPatch) -> FakeRun:
    run = FakeRun()
    monkeypatch.setattr(docker.subprocess, "run", run)
    return run


def test_commands_use_list_args_and_timeout(fake: FakeRun) -> None:
    DockerClient().stop("packagescope-col-x")
    call = fake.calls[0]
    assert call["cmd"] == ["docker", "stop", "-t", "2", "packagescope-col-x"]
    assert call["timeout"] > 0
    assert "shell" not in call
    assert call["encoding"] == "utf-8"
    assert call["errors"] == "replace"


def test_daemon_down_maps_to_unavailable(fake: FakeRun) -> None:
    fake.returncode, fake.stderr = 1, DAEMON_DOWN
    with pytest.raises(DockerUnavailableError, match="start Docker Desktop"):
        DockerClient().server_version()


def test_daemon_down_detected_even_for_unchecked_calls(fake: FakeRun) -> None:
    fake.returncode, fake.stderr = 1, DAEMON_DOWN
    with pytest.raises(DockerUnavailableError):
        DockerClient().run(["run", "--rm", "img"], timeout=5)


def test_missing_cli_maps_to_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*args: Any, **kwargs: Any) -> None:
        raise FileNotFoundError("docker")

    monkeypatch.setattr(docker.subprocess, "run", boom)
    with pytest.raises(DockerUnavailableError, match="not found"):
        DockerClient().client_version()


def test_timeout_maps_to_docker_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    def slow(cmd: list[str], **kwargs: Any) -> None:
        raise subprocess.TimeoutExpired(cmd, kwargs["timeout"])

    monkeypatch.setattr(docker.subprocess, "run", slow)
    with pytest.raises(DockerTimeoutError):
        DockerClient().logs("x")


def test_failure_carries_stderr(fake: FakeRun) -> None:
    fake.returncode, fake.stderr = 1, "Error response from daemon: network with name x exists"
    with pytest.raises(DockerError) as info:
        DockerClient().network_create_internal("x")
    assert "network with name x exists" in str(info.value)
    assert info.value.returncode == 1


def test_image_id_missing_returns_none(fake: FakeRun) -> None:
    fake.returncode, fake.stderr = 1, "Error response from daemon: No such image: nope:latest"
    assert DockerClient().image_id("nope:latest") is None


def test_network_inspect_parses_json(fake: FakeRun) -> None:
    fake.stdout = '[{"Name": "packagescope-net", "Internal": true}]'
    assert DockerClient().network_inspect("packagescope-net") == {
        "Name": "packagescope-net",
        "Internal": True,
    }


def test_network_inspect_accepts_docker_missing_network_wording(fake: FakeRun) -> None:
    fake.returncode = 1
    fake.stderr = "Error response from daemon: network packagescope-net not found"
    assert DockerClient().network_inspect("packagescope-net") is None


def test_network_inspect_keeps_other_errors_visible(fake: FakeRun) -> None:
    fake.returncode = 1
    fake.stderr = "Error response from daemon: permission denied"
    with pytest.raises(DockerError, match="permission denied"):
        DockerClient().network_inspect("packagescope-net")


def test_network_create_is_internal(fake: FakeRun) -> None:
    DockerClient().network_create_internal("packagescope-net")
    assert fake.calls[0]["cmd"] == [
        "docker",
        "network",
        "create",
        "--internal",
        "--driver",
        "bridge",
        "packagescope-net",
    ]


def test_list_containers_filters_by_prefix(fake: FakeRun) -> None:
    fake.stdout = "packagescope-sbx-b\nother-packagescope-x\npackagescope-col-a\n"
    assert DockerClient().list_containers("packagescope-") == [
        "packagescope-col-a",
        "packagescope-sbx-b",
    ]


def test_client_version_parsed(fake: FakeRun) -> None:
    fake.stdout = "Docker version 29.5.3, build abcdef0\n"
    assert DockerClient().client_version() == "29.5.3"


def test_run_passes_stdin(fake: FakeRun) -> None:
    DockerClient().run(["run", "-i", "img"], timeout=10, input_text="PSCANARY-x\n")
    assert fake.calls[0]["input"] == "PSCANARY-x\n"
