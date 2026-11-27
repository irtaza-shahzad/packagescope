"""Thin wrapper around the docker CLI (ADR-0002): list arguments, timeouts, clear errors."""

from __future__ import annotations

import json
import logging
import re
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT_S = 60
BUILD_TIMEOUT_S = 1800

DAEMON_DOWN_MESSAGE = "docker daemon not reachable -> start Docker Desktop and retry"
CLI_MISSING_MESSAGE = "docker CLI not found on PATH -> install Docker Desktop"

_UNAVAILABLE_MARKERS = (
    "failed to connect to the docker api",
    "cannot connect to the docker daemon",
    "error during connect",
    "is the docker daemon running",
    "dockerdesktoplinuxengine",
)
_MISSING_MARKERS = ("no such image", "no such container", "no such network", "no such object")


class DockerError(Exception):
    """A docker command failed."""

    def __init__(self, message: str, *, stderr: str = "", returncode: int | None = None) -> None:
        super().__init__(message)
        self.stderr = stderr
        self.returncode = returncode


class DockerUnavailableError(DockerError):
    """The docker CLI is missing or the daemon cannot be reached."""


class DockerTimeoutError(DockerError):
    """A docker command did not finish within its timeout."""


def _is_unavailable(stderr: str) -> bool:
    lowered = stderr.lower()
    return any(marker in lowered for marker in _UNAVAILABLE_MARKERS)


def _is_missing(stderr: str) -> bool:
    lowered = stderr.lower()
    return any(marker in lowered for marker in _MISSING_MARKERS) or bool(
        re.search(r"\bnetwork\s+\S+\s+not found\b", lowered)
    )


def _last_line(text: str) -> str:
    lines = [line for line in text.strip().splitlines() if line.strip()]
    return lines[-1] if lines else ""


class DockerClient:
    """Runs docker CLI commands. Every method uses list arguments and a timeout."""

    def __init__(self, executable: str = "docker") -> None:
        self.executable = executable

    def _run(
        self,
        args: Sequence[str],
        *,
        timeout: float = DEFAULT_TIMEOUT_S,
        check: bool = True,
        input_text: str | None = None,
        capture: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        cmd = [self.executable, *args]
        logger.debug("docker %s", " ".join(args))
        try:
            result = subprocess.run(
                cmd,
                capture_output=capture,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                input=input_text,
                check=False,
            )
        except FileNotFoundError as exc:
            raise DockerUnavailableError(CLI_MISSING_MESSAGE) from exc
        except subprocess.TimeoutExpired as exc:
            raise DockerTimeoutError(f"docker {args[0]} timed out after {timeout:g} s") from exc
        stderr = result.stderr or ""
        if result.returncode != 0 and _is_unavailable(stderr):
            raise DockerUnavailableError(
                DAEMON_DOWN_MESSAGE, stderr=stderr, returncode=result.returncode
            )
        if check and result.returncode != 0:
            raise DockerError(
                f"docker {args[0]} failed (exit {result.returncode}): {_last_line(stderr)}",
                stderr=stderr,
                returncode=result.returncode,
            )
        return result

    # versions -------------------------------------------------------------------------------

    def client_version(self) -> str:
        out = self._run(["--version"], timeout=15).stdout
        match = re.search(r"version\s+([^\s,]+)", out)
        return match.group(1) if match else out.strip()

    def server_version(self) -> str:
        return self._run(["version", "--format", "{{.Server.Version}}"], timeout=20).stdout.strip()

    # images ---------------------------------------------------------------------------------

    def build(
        self, context: Path, tag: str, *, no_cache: bool = False, stream: bool = False
    ) -> None:
        args = ["build", "-t", tag]
        if no_cache:
            args.append("--no-cache")
        args.append(str(context))
        self._run(args, timeout=BUILD_TIMEOUT_S, capture=not stream)

    def image_id(self, tag: str) -> str | None:
        result = self._run(["image", "inspect", "--format", "{{.Id}}", tag], check=False)
        if result.returncode != 0:
            if _is_missing(result.stderr or ""):
                return None
            raise DockerError(
                f"docker image inspect failed: {_last_line(result.stderr or '')}",
                stderr=result.stderr or "",
                returncode=result.returncode,
            )
        return result.stdout.strip()

    # networks -------------------------------------------------------------------------------

    def network_inspect(self, name: str) -> dict[str, Any] | None:
        result = self._run(["network", "inspect", name], check=False)
        if result.returncode != 0:
            if _is_missing(result.stderr or ""):
                return None
            raise DockerError(
                f"docker network inspect failed: {_last_line(result.stderr or '')}",
                stderr=result.stderr or "",
                returncode=result.returncode,
            )
        data = json.loads(result.stdout)
        return data[0] if data else None

    def network_containers(self, name: str) -> list[str]:
        """Names of the containers attached to network `name` (empty if it does not exist)."""
        network = self.network_inspect(name) or {}
        attached = network.get("Containers") or {}
        return sorted(str(entry.get("Name", "")) for entry in attached.values())

    def network_exists(self, name: str) -> bool:
        return self.network_inspect(name) is not None

    def network_create_internal(self, name: str) -> None:
        self._run(["network", "create", "--internal", "--driver", "bridge", name])

    def network_remove(self, name: str) -> None:
        result = self._run(["network", "rm", name], check=False)
        if result.returncode != 0 and not _is_missing(result.stderr or ""):
            raise DockerError(
                f"docker network rm failed: {_last_line(result.stderr or '')}",
                stderr=result.stderr or "",
                returncode=result.returncode,
            )

    # containers -----------------------------------------------------------------------------

    def run(
        self, args: Sequence[str], *, timeout: float, input_text: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        """Run `docker <args>` (args start with "run") and return the result without checking."""
        return self._run(args, timeout=timeout, check=False, input_text=input_text)

    def run_detached(self, args: Sequence[str]) -> str:
        """Run `docker run -d <args>` and return the container ID."""
        return self._run(["run", "-d", *args]).stdout.strip()

    def logs(self, name: str) -> str:
        result = self._run(["logs", name], timeout=15, check=False)
        return (result.stdout or "") + (result.stderr or "")

    def inspect(self, name: str) -> dict[str, Any] | None:
        result = self._run(["inspect", name], timeout=15, check=False)
        if result.returncode != 0:
            return None
        data = json.loads(result.stdout)
        return data[0] if data else None

    def inspect_ip(self, name: str, network: str) -> str:
        template = '{{(index .NetworkSettings.Networks "' + network + '").IPAddress}}'
        return self._run(["inspect", "--format", template, name], timeout=15).stdout.strip()

    def stop(self, name: str, *, grace_s: int = 2) -> None:
        self._run(["stop", "-t", str(grace_s), name], timeout=grace_s + 30, check=False)

    def kill(self, name: str) -> None:
        self._run(["kill", name], timeout=30, check=False)

    def rm_force(self, name: str) -> None:
        self._run(["rm", "-f", name], timeout=30, check=False)

    def list_containers(self, prefix: str) -> list[str]:
        out = self._run(
            ["ps", "-a", "--filter", f"name={prefix}", "--format", "{{.Names}}"], timeout=15
        ).stdout
        return sorted(name for name in out.split() if name.startswith(prefix))
