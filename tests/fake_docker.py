"""A Docker stand-in whose sandbox run drops recorded fixture traces into the run directory.

The whole post-run pipeline (events, rules, verdict, report) then runs without containers.
"""

from __future__ import annotations

import base64
import json
import shutil
import subprocess
from pathlib import Path

from packagescope.sandbox.docker import DockerTimeoutError
from tests.support import REPO_ROOT

TRACES = REPO_ROOT / "tests" / "fixtures" / "traces"


class FakeDocker:
    def __init__(
        self,
        version: str,
        *,
        collector_log: bool = True,
        deliver_canary: bool = False,
        watchdog_timeout: bool = False,
        foreign: str | None = None,
        foreign_after_collector: bool = False,
    ) -> None:
        self.version = version
        self.collector_log = collector_log
        self.deliver_canary = deliver_canary
        self.watchdog_timeout = watchdog_timeout
        self.foreign = foreign
        self.foreign_after_collector = foreign_after_collector
        self.attached: list[str] = []
        self.calls: list[str] = []
        self.killed: list[str] = []
        self.removed: list[str] = []

    def image_id(self, image: str) -> str:
        return "sha256:fake"

    def network_inspect(self, name: str) -> dict:
        return {"Internal": True}

    def network_containers(self, name: str) -> list[str]:
        if self.foreign and not self.foreign_after_collector:
            return sorted([self.foreign, *self.attached])
        return sorted(self.attached)

    def run_detached(self, args: list[str]) -> str:
        self.calls.append("collector")
        self.attached.append(args[args.index("--name") + 1])
        if self.foreign and self.foreign_after_collector:
            self.attached.append(self.foreign)
        mount = next(a for a in args if a.endswith(":/out"))
        if self.collector_log:
            Path(mount[: -len(":/out")], "collector.jsonl").touch()
        return "cid"

    def logs(self, name: str) -> str:
        return "READY\n"

    def inspect_ip(self, name: str, network: str) -> str:
        return "172.22.0.2"

    def server_version(self) -> str:
        return "29.5.3"

    def stop(self, name: str) -> None:
        self.calls.append("stop")

    def kill(self, name: str) -> None:
        self.calls.append("kill")
        self.killed.append(name)

    def rm_force(self, name: str) -> None:
        self.calls.append("rm")
        self.removed.append(name)
        if name in self.attached:
            self.attached.remove(name)

    def run(self, args: list[str], timeout: float | None = None, input_text: str | None = None):
        mounts = [a for a in args if a.endswith(":/out")]
        if not mounts:
            return subprocess.CompletedProcess(args, 0, "v22.23.5\n10.9.9\nstrace 6.1\n", "")
        self.calls.append("sandbox")
        raw = Path(mounts[0][: -len(":/out")])
        stem = f"datefmt-demo-{self.version}"
        text = (TRACES / f"{stem}.phases.log").read_text(encoding="utf-8")
        marks = [m for m in text.splitlines() if m.strip()]
        if self.watchdog_timeout:
            shutil.copyfile(TRACES / f"{stem}.install.trace", raw / "install.trace")
            started = [m for m in marks if m.split()[0] in ("harness_start", "install_start")]
            (raw / "phases.log").write_text("\n".join(started) + "\n", encoding="utf-8")
            raise DockerTimeoutError(f"docker run exceeded {timeout} s")
        for phase in ("install", "use"):
            shutil.copyfile(TRACES / f"{stem}.{phase}.trace", raw / f"{phase}.trace")
            (raw / f"{phase}.exit").write_text("0\n", encoding="utf-8")
        (raw / "phases.log").write_text("\n".join(marks) + "\n", encoding="utf-8")
        if self.deliver_canary and input_text:
            install_end = next(float(m.split()[1]) for m in marks if m.startswith("install_end"))
            body = json.dumps({"creds": f"aws_secret_access_key = {input_text.strip()}"})
            record = {
                "ts": install_end - 0.5,
                "method": "POST",
                "path": "/collect",
                "body_b64": base64.b64encode(body.encode()).decode("ascii"),
                "body_len": len(body),
                "truncated": False,
            }
            with (raw / "collector" / "collector.jsonl").open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record) + "\n")
        return subprocess.CompletedProcess(args, 0, "", "")
