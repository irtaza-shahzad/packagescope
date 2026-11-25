"""Advisories remain separate from observed behaviour and compare correctly."""

from __future__ import annotations

from pathlib import Path

import pytest

from packagescope import catalog, cli
from packagescope.advisory.summary import load_summary
from packagescope.analysis.compare import ScanResult, advisory_delta
from packagescope.analysis.verdict import NO_VIOLATIONS_OBSERVED, verdict

ROOT = Path(__file__).resolve().parents[2]


def _scan(version: str) -> ScanResult:
    target = catalog.load_catalog(ROOT).resolve(f"lodash@{version}")
    return ScanResult(
        ROOT,
        {"advisory": load_summary(ROOT, target), "package": {"name": "lodash", "version": version}},
        {},
    )


def test_advisory_delta_uses_recorded_ids() -> None:
    """T-P5-10"""
    old, new = _scan("4.17.20"), _scan("4.17.21")
    delta = advisory_delta(old, new)
    assert delta["old"]["counts"] == old.report["advisory"]["counts"]
    assert delta["new"]["counts"] == new.report["advisory"]["counts"]
    old_ids = {item["ghsa"] for item in old.report["advisory"]["advisories"]}
    new_ids = {item["ghsa"] for item in new.report["advisory"]["advisories"]}
    assert {item["ghsa"] for item in delta["resolved_advisories"]} == old_ids - new_ids
    assert {item["ghsa"] for item in delta["new_advisories"]} == new_ids - old_ids
    new.report["advisory"] = {"status": "unavailable", "counts": None, "advisories": []}
    unavailable_delta = advisory_delta(old, new)
    assert unavailable_delta["new"]["counts"] is None
    assert unavailable_delta["resolved_advisories"] == []


def test_high_advisory_does_not_change_behavior_verdict() -> None:
    """T-P5-11"""
    target = catalog.load_catalog(ROOT).resolve("lodash@4.17.20")
    advisory = load_summary(ROOT, target)
    assert advisory["counts"]["high"] > 0
    assert verdict(0, "complete") == NO_VIOLATIONS_OBSERVED


def test_tampered_vendored_archive_is_refused_before_docker(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """T-P5-12"""
    target = catalog.load_catalog(tmp_repo).resolve("lodash@4.17.20")
    path = tmp_repo / target.tarball
    path.parent.mkdir(parents=True)
    path.write_bytes(b"original")
    catalog.write_lock(
        tmp_repo, {target.spec: {"path": target.tarball, "sha256": catalog.sha256_file(path)}}
    )
    path.write_bytes(b"tampered")

    monkeypatch.setattr(cli, "DockerClient", object)
    assert cli.main(["--repo-root", str(tmp_repo), "scan", target.spec]) == cli.EXIT_ENVIRONMENT
    assert "hash mismatch" in capsys.readouterr().err


def test_advisory_command_reports_recorded_snapshot(capsys: pytest.CaptureFixture[str]) -> None:
    """T-P5-03"""
    assert cli.main(["--repo-root", str(ROOT), "advisory", "lodash@4.17.20"]) == 0
    output = capsys.readouterr().out
    assert "AVAILABLE" in output and "npm audit" in output
    assert output.isascii()
