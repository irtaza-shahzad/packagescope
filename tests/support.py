"""Shared helpers for integration and e2e tests."""

from __future__ import annotations

import base64
import json
import re
import secrets
import subprocess
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from packagescope import config
from packagescope.sandbox import runner
from packagescope.sandbox.docker import DockerClient

REPO_ROOT = Path(__file__).resolve().parents[1]

_OPEN_SYSCALLS = ("open", "openat", "openat2", "creat")


def find_opens(trace: Path, path: str) -> list[str]:
    """Trace lines where an open-family syscall names `path` (first-detection helper, P1.7).

    Superseded by the trace parser in Phase 2; kept deliberately simple."""
    pattern = re.compile(r"\b(?:" + "|".join(_OPEN_SYSCALLS) + r")\(.*\"" + re.escape(path) + r"\"")
    text = trace.read_text(encoding="utf-8", errors="replace")
    return [line for line in text.splitlines() if pattern.search(line)]


def inet_connects(trace: Path) -> list[str]:
    text = trace.read_text(encoding="utf-8", errors="replace")
    return [
        line for line in text.splitlines() if re.search(r"\bconnect\(.*sa_family=AF_INET6?\b", line)
    ]


def collector_records(run_dir: Path) -> list[dict[str, Any]]:
    path = run_dir / "raw" / "collector" / "collector.jsonl"
    if not path.is_file():
        return []
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    for record in records:
        record["body"] = base64.b64decode(record["body_b64"]).decode("utf-8", errors="replace")
    return records


@dataclass
class Session:
    client: DockerClient
    run_id: str
    run_dir: Path

    def write_input(self, name: str, content: str | bytes) -> None:
        data = content.encode("utf-8") if isinstance(content, str) else content
        (self.run_dir / "input" / name).write_bytes(data)

    def _base_args(self) -> list[str]:
        return runner.sandbox_args(
            self.run_id, self.run_dir, phases=["install"], install_timeout_s=60, use_timeout_s=30
        )

    def sh(self, script: str, timeout: float = 120) -> subprocess.CompletedProcess[str]:
        """Run `sh -c script` in a sandbox container with the runner's exact hardening."""
        args = self._base_args()
        cmd = [*args[:-1], "--entrypoint", "sh", args[-1], "-c", script]
        return self.client.run(cmd, timeout=timeout, input_text="")

    def start_detached(self, seconds: int = 60) -> str:
        args = self._base_args()
        name = f"{config.CONTAINER_PREFIX}sbx-{self.run_id}"
        cmd = ["run", "-d", *args[1:-1], "--entrypoint", "sleep", args[-1], str(seconds)]
        self.client.run(cmd, timeout=60)
        return name


@contextmanager
def sandbox_session(tmp_path: Path, *, collector: bool = True) -> Iterator[Session]:
    """A run dir plus (optionally) a running per-run collector; everything removed afterwards."""
    client = DockerClient()
    runner.ensure_network(client)
    run_id = f"test-{secrets.token_hex(4)}"
    run_dir = (tmp_path / run_id).resolve()
    (run_dir / "input").mkdir(parents=True)
    (run_dir / "raw" / "collector").mkdir(parents=True)
    session = Session(client, run_id, run_dir)
    sandbox = f"{config.CONTAINER_PREFIX}sbx-{run_id}"
    collector_name = f"{config.CONTAINER_PREFIX}col-{run_id}"
    try:
        if collector:
            ready, _ = runner.start_collector(client, run_id, run_dir)
            assert ready, "collector did not become READY"
        yield session
    finally:
        client.stop(collector_name)
        client.rm_force(sandbox)
        client.rm_force(collector_name)
