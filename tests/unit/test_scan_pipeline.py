"""run_scan end to end on recorded traces: events, rules, verdict, report.json and the CLI.

Docker is replaced by ``tests.fake_docker.FakeDocker``, so no containers are needed.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from packagescope import cli
from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from packagescope.trace import events as ev
from tests.fake_docker import FakeDocker


@pytest.fixture
def built_repo(tmp_repo: Path) -> Path:
    build_controlled(tmp_repo, load_catalog(tmp_repo))
    return tmp_repo


def scan(repo: Path, spec: str, out: Path, fake: FakeDocker) -> runner.RunResult:
    target = load_catalog(repo).resolve(spec)
    return runner.run_scan(repo, target, runner.RunOptions(out_dir=out), fake)


def test_run_scan_writes_events_and_parse_stats(built_repo, tmp_path):
    """T-P2-10"""
    result = scan(built_repo, "datefmt-demo@1.1.0", tmp_path / "runs", FakeDocker("1.1.0"))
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


def test_payload_run_report_matches_ground_truth(built_repo, tmp_path):
    """T-P3-11 (offline): recorded 1.1.0 traces plus a canary delivery give the S2 findings."""
    fake = FakeDocker("1.1.0", deliver_canary=True)
    result = scan(built_repo, "datefmt-demo@1.1.0", tmp_path, fake)
    report = json.loads((result.run_dir / "report.json").read_text(encoding="utf-8"))
    assert report == result.report
    assert report["verdict"] == "REVIEW_REQUIRED"
    assert report["completeness"] == "complete"
    assert report["exit_code"] == 1
    keys = {(f["rule_id"], f["phase"], f["target"]) for f in report["findings"]}
    assert keys == {
        ("PS-R1", "install", "/home/sandbox/.aws/credentials"),
        ("PS-R2", "install", "203.0.113.10:80"),
        ("PS-R2", "install", "dns-resolver:53"),
        ("PS-R2", "install", "collector:8080"),
        ("PS-R3", "install", "/usr/bin/uname"),
        ("PS-R4", "install", "collector:8080"),
        ("PS-R5", "install", "/home/sandbox/.aws/credentials"),
    }
    r4 = next(f for f in report["findings"] if f["rule_id"] == "PS-R4")
    assert r4["extra"]["canary_delivered"] is True
    assert all(f["evidence"] for f in report["findings"])
    assert report["network"]["deliveries"][0]["canary_delivered"] is True
    assert len(report["network"]["attempts"]) == 3
    assert report["advisory"]["reason"] == "not_published"
    assert "does not certify" in report["disclaimer"]
    flagged = [a for a in report["observed_actions"] if a["rule_ids"]]
    assert {a["target"] for a in flagged} >= {"/home/sandbox/.aws/credentials", "/usr/bin/uname"}
    assert set(report["timing"]) == {"analysis_s", "install_s", "sandbox_s", "total_s", "use_s"}


def test_missing_collector_log_is_never_clean(built_repo, tmp_path):
    """T-P3-08: a benign trace without collector evidence is INCONCLUSIVE, not clean."""
    fake = FakeDocker("1.0.0", collector_log=False)
    result = scan(built_repo, "datefmt-demo@1.0.0", tmp_path, fake)
    assert result.report["verdict"] == "INCONCLUSIVE"
    assert result.report["incompleteness_reasons"] == ["collector_unavailable"]
    assert result.report["exit_code"] == 3


def test_scan_prints_summary_and_exits_by_verdict(built_repo, tmp_path, monkeypatch, capsys):
    """T-P3-18"""
    monkeypatch.setattr(cli, "DockerClient", lambda: FakeDocker("1.0.0"))
    code = cli.main(
        ["--repo-root", str(built_repo), "scan", "datefmt-demo@1.0.0", "--out", str(tmp_path)]
    )
    out = capsys.readouterr().out
    assert code == cli.EXIT_OK
    assert "Verdict:      NO_VIOLATIONS_OBSERVED  (test complete)" in out
    assert "Findings:     0" in out
    assert "Phases:       install completed" in out
    assert "0 unparsed" in out
    assert "report.html" in out
    assert list(tmp_path.glob("*/report.html"))
    assert list(tmp_path.glob("*/report.md"))
    assert out.isascii()
    assert "safe" not in out.lower()


def test_scan_runs_report_consistency(built_repo, tmp_path, monkeypatch, capsys):
    """T-P3-18"""
    monkeypatch.setattr(cli, "DockerClient", lambda: FakeDocker("1.1.0", deliver_canary=True))
    args = ["scan", "datefmt-demo@1.1.0", "--out", str(tmp_path)]
    code = cli.main(["--repo-root", str(built_repo), *args, "--runs", "2"])
    out = capsys.readouterr().out
    assert code == cli.EXIT_REVIEW_REQUIRED
    assert out.count("PackageScope scan: datefmt-demo@1.1.0") == 2
    assert "Consistency:  consistent across 2 runs (REVIEW_REQUIRED x2; identical findings)" in out
    assert "[HIGH]   PS-R1 install" in out

    assert cli.main(["-q", "--repo-root", str(built_repo), *args]) == cli.EXIT_REVIEW_REQUIRED
    (line,) = capsys.readouterr().out.splitlines()
    assert line.startswith("REVIEW_REQUIRED datefmt-demo@1.1.0 findings=7 completeness=complete")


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
