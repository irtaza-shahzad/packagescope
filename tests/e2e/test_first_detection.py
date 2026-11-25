from __future__ import annotations

import pytest

from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from packagescope.trace.events import read_events
from tests.support import REPO_ROOT, collector_records, find_opens, inet_connects

pytestmark = pytest.mark.docker

CREDENTIALS = "/home/sandbox/.aws/credentials"


@pytest.fixture(scope="module")
def runs(tmp_path_factory: pytest.TempPathFactory) -> dict[str, runner.RunResult]:
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    cat = load_catalog(REPO_ROOT)
    out = tmp_path_factory.mktemp("runs")
    return {
        version: runner.run_scan(
            REPO_ROOT, cat.resolve(f"datefmt-demo@{version}"), runner.RunOptions(out_dir=out)
        )
        for version in ("1.0.0", "1.1.0")
    }


def test_first_detection_credentials_read_only_in_payload_version(
    runs: dict[str, runner.RunResult],
) -> None:
    """T-P1-05"""
    benign, payload = runs["1.0.0"], runs["1.1.0"]
    assert runner.phase_exit_code(benign.run_dir, "install") == 0
    assert runner.phase_exit_code(payload.run_dir, "install") == 0
    assert find_opens(payload.run_dir / "raw" / "install.trace", CREDENTIALS)
    assert not find_opens(benign.run_dir / "raw" / "install.trace", CREDENTIALS)


def test_benign_baseline_install_has_no_inet_connects(runs: dict[str, runner.RunResult]) -> None:
    """Exit gate 2 (R-02)."""
    assert inet_connects(runs["1.0.0"].run_dir / "raw" / "install.trace") == []


def test_payload_delivers_canary_to_collector(runs: dict[str, runner.RunResult]) -> None:
    payload = runs["1.1.0"]
    records = collector_records(payload.run_dir)
    assert len(records) == 1
    assert payload.manifest["canary"] in records[0]["body"]
    assert collector_records(runs["1.0.0"].run_dir) == []
    assert payload.manifest["network"]["collector_ready"] is True


def test_events_jsonl_carries_attributed_credentials_event(
    runs: dict[str, runner.RunResult],
) -> None:
    """Phase 2 exit gate 2."""
    payload_events = read_events(runs["1.1.0"].run_dir / "events.jsonl")
    hits = [e for e in payload_events if e.signature == f"file:read:{CREDENTIALS}"]
    assert len(hits) == 1
    assert hits[0].process.argv == ["node", "lib/setup.js"]
    assert hits[0].evidence.file == "raw/install.trace"
    network = {e.target for e in payload_events if e.category == "network"}
    assert {"collector:8080", "203.0.113.10:80"} <= network
    benign_events = read_events(runs["1.0.0"].run_dir / "events.jsonl")
    assert not any(e.target == CREDENTIALS for e in benign_events)
    assert not any(e.category == "network" for e in benign_events)
    for result in runs.values():
        assert result.analysis is not None
        for stats in result.analysis.stats.values():
            assert stats.unparsed_ratio < 0.01


def test_use_phase_completes_with_correct_output(runs: dict[str, runner.RunResult]) -> None:
    for result in runs.values():
        assert runner.phase_exit_code(result.run_dir, "use") == 0
        stdout = (result.run_dir / "raw" / "use.stdout.log").read_text(encoding="utf-8")
        assert "PASS format: 2026-11-25 10:30:00" in stdout
        assert "FAIL" not in stdout
