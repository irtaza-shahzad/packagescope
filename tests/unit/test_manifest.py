"""manifest.json and report.json carry every DATA-CONTRACTS field with the right types."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from tests.fake_docker import FakeDocker

OPT_STR = (str, type(None))
OPT_INT = (int, type(None))
OPT_NUM = (int, float, type(None))

MANIFEST_SCHEMA: dict[str, object] = {
    "schema_version": str,
    "run_id": str,
    "repeat_index": int,
    "tool": {"name": str, "version": str, "git_commit": OPT_STR},
    "package": {"name": str, "version": str, "kind": str, "tarball": str, "sha256": str},
    "usage_script": {"path": str, "sha256": str},
    "phases_requested": list,
    "environment": {
        "image": str,
        "image_id": str,
        "node_version": OPT_STR,
        "npm_version": OPT_STR,
        "strace_version": OPT_STR,
        "docker_version": OPT_STR,
        "host_os": str,
        "python_version": str,
    },
    "limits": {
        "install_timeout_s": int,
        "use_timeout_s": int,
        "watchdog_s": int,
        "memory": str,
        "cpus": (int, float),
        "pids_limit": int,
        "file_size_blocks": int,
    },
    "network": {"name": str, "internal": bool, "collector_ip": OPT_STR, "collector_ready": bool},
    "docker_run_args": list,
    "policy": {"path": str, "sha256": str},
    "canary": str,
    "started_at": str,
    "finished_at": str,
    "sandbox_exit_code": OPT_INT,
    "sandbox_s": OPT_NUM,
    "watchdog_fired": bool,
}

REPORT_KEYS = {
    "schema_version",
    "report_type",
    "generated_at",
    "run_id",
    "package",
    "verdict",
    "verdict_text",
    "completeness",
    "incompleteness_reasons",
    "incompleteness_texts",
    "exit_code",
    "headline",
    "phases",
    "findings",
    "observed_actions",
    "network",
    "advisory",
    "coverage",
    "timing",
    "stats",
    "manifest_file",
    "disclaimer",
}


def check(value: object, schema: object, where: str) -> None:
    if isinstance(schema, dict):
        assert isinstance(value, dict), where
        assert set(value) == set(schema), f"{where}: {sorted(set(value) ^ set(schema))}"
        for key, sub in schema.items():
            check(value[key], sub, f"{where}.{key}")
    else:
        assert isinstance(value, schema), f"{where}: {type(value).__name__}"  # type: ignore[arg-type]


@pytest.fixture
def run_dir(tmp_repo: Path, tmp_path: Path) -> Path:
    build_controlled(tmp_repo, load_catalog(tmp_repo))
    target = load_catalog(tmp_repo).resolve("datefmt-demo@1.1.0")
    result = runner.run_scan(
        tmp_repo, target, runner.RunOptions(out_dir=tmp_path / "runs"), FakeDocker("1.1.0")
    )
    return result.run_dir


def test_manifest_has_every_contract_field_with_types(run_dir):
    """T-P3-14"""
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    check(manifest, MANIFEST_SCHEMA, "manifest")
    assert manifest["run_id"] == run_dir.name
    assert manifest["canary"].startswith(f"PSCANARY-{manifest['run_id']}-")
    assert manifest["phases_requested"] == ["install", "use"]
    assert manifest["limits"]["watchdog_s"] == 90 + 30 + 60
    assert manifest["docker_run_args"][0] == "run"
    assert manifest["canary"] not in " ".join(manifest["docker_run_args"])


def test_report_has_every_contract_field(run_dir):
    """T-P3-14: report.json top level (DATA-CONTRACTS section 7)."""
    report = json.loads((run_dir / "report.json").read_text(encoding="utf-8"))
    assert set(report) == REPORT_KEYS
    assert report["report_type"] == "scan"
    assert set(report["network"]) == {"attempts", "deliveries", "collector_available"}
    assert set(report["coverage"]) == {"tested", "not_tested"}
    assert set(report["stats"]) == {"events", "observed_actions", "findings_by_severity"}
    assert [p["phase"] for p in report["phases"]] == ["install", "use"]
    for finding in report["findings"]:
        assert set(finding) == {
            "id",
            "rule_id",
            "rule_name",
            "severity",
            "phase",
            "title",
            "description",
            "target",
            "process",
            "first_t_rel_s",
            "count",
            "event_ids",
            "evidence",
            "extra",
        }
