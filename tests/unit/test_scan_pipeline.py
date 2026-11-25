"""run_scan writes events.jsonl/parse_stats.json and scan prints counts (Phase 2, P2.8).

Docker is replaced by a fake whose sandbox run drops the recorded Phase 1 fixture traces
into the run directory, so the whole post-run pipeline runs without containers.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from packagescope import cli
from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from packagescope.trace import events as ev
from tests.support import REPO_ROOT

FIXTURES = REPO_ROOT / "tests" / "fixtures"


class FakeDocker:
    def __init__(self, version: str) -> None:
        self.version = version
        self.calls: list[str] = []

    def image_id(self, image: str) -> str:
        return "sha256:fake"

    def network_inspect(self, name: str) -> dict:
        return {"Internal": True}

    def run_detached(self, args: list[str]) -> str:
        self.calls.append("collector")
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

    def rm_force(self, name: str) -> None:
        self.calls.append("rm")

    def run(self, args: list[str], timeout: float | None = None, input_text: str | None = None):
        mounts = [a for a in args if a.endswith(":/out")]
        if not mounts:
            return subprocess.CompletedProcess(args, 0, "v22.23.5\n10.9.9\nstrace 6.1\n", "")
        self.calls.append("sandbox")
        raw = Path(mounts[0][: -len(":/out")])
        stem = f"datefmt-demo-{self.version}"
        for phase in ("install", "use"):
            shutil.copyfile(FIXTURES / "traces" / f"{stem}.{phase}.trace", raw / f"{phase}.trace")
            (raw / f"{phase}.exit").write_text("0\n", encoding="utf-8")
        shutil.copyfile(FIXTURES / "traces" / f"{stem}.phases.log", raw / "phases.log")
        return subprocess.CompletedProcess(args, 0, "", "")


@pytest.fixture
def built_repo(tmp_repo: Path) -> Path:
    build_controlled(tmp_repo, load_catalog(tmp_repo))
    return tmp_repo


def test_run_scan_writes_events_and_parse_stats(built_repo, tmp_path):
    """T-P2-10"""
    target = load_catalog(built_repo).resolve("datefmt-demo@1.1.0")
    options = runner.RunOptions(out_dir=tmp_path / "runs")
    result = runner.run_scan(built_repo, target, options, FakeDocker("1.1.0"))
    events = ev.read_events(result.run_dir / "events.jsonl")
    creds = [e for e in events if e.target == "/home/sandbox/.aws/credentials"]
    assert len(creds) == 1
    assert creds[0].process.argv == ["node", "lib/setup.js"]
    assert {e.target for e in events if e.category == "network"} == {
        "203.0.113.10:80",
        "collector:8080",
        "dns-resolver:53",
    }
    stats = json.loads((result.run_dir / "parse_stats.json").read_text(encoding="utf-8"))
    assert set(stats["phases"]) == {"install", "use"}
    assert stats["phases"]["install"]["unparsed"] == 0
    assert result.manifest["policy"]["path"].endswith("src/packagescope/policy/default_policy.toml")
    assert len(result.manifest["policy"]["sha256"]) == 64
    assert result.analysis is not None
    assert result.analysis.counts()["install"]["network"] == 3


def test_scan_prints_event_counts_per_phase(built_repo, tmp_path, monkeypatch, capsys):
    """T-P2-10"""
    monkeypatch.setattr(cli, "DockerClient", lambda: FakeDocker("1.0.0"))
    code = cli.main(
        ["--repo-root", str(built_repo), "scan", "datefmt-demo@1.0.0", "--out", str(tmp_path)]
    )
    out = capsys.readouterr().out
    assert code == cli.EXIT_INCONCLUSIVE
    assert "Events install: file " in out
    assert ", network 0, process 3" in out
    assert "Events use:     file " in out
    assert "0 unparsed" in out
    assert "INCONCLUSIVE" in out
    assert "safe" not in out.lower()


def test_scan_with_broken_policy_is_environment_error(built_repo, tmp_path, monkeypatch, capsys):
    """T-P2-10"""
    fake = FakeDocker("1.0.0")
    monkeypatch.setattr(cli, "DockerClient", lambda: fake)
    bad = tmp_path / "bad.toml"
    bad.write_text("= nope", encoding="utf-8")
    code = cli.main(
        [
            "--repo-root",
            str(built_repo),
            "scan",
            "datefmt-demo@1.0.0",
            "--out",
            str(tmp_path),
            "--policy",
            str(bad),
        ]
    )
    assert code == cli.EXIT_ENVIRONMENT
    assert "not valid TOML" in capsys.readouterr().err
    assert "sandbox" not in fake.calls


def test_phase_without_trace_is_reported(tmp_path):
    """T-P2-10"""
    analysis = ev.TraceAnalysis(traces_present={"install": False, "use": False})
    result = runner.RunResult("r", tmp_path, {}, analysis)
    assert cli._event_lines(result) == ["Events install: no trace", "Events use:     no trace"]
    assert cli._event_lines(runner.RunResult("r", tmp_path, {})) == ["Events:     not analysed"]
