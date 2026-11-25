"""Recorded npm audit summaries are derived from their raw snapshots."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from packagescope.advisory.summary import load_summary
from packagescope.catalog import Target, load_catalog

ROOT = Path(__file__).resolve().parents[2]
AUDIT_FIXTURES = ROOT / "tests" / "fixtures" / "audit"


@pytest.mark.parametrize("target", [t for t in load_catalog(ROOT).targets if t.registry])
def test_recorded_counts_match_raw_metadata(target: Target) -> None:
    """T-P5-01: never infer advisory counts from list length."""
    summary = load_summary(ROOT, target)
    raw = json.loads((ROOT / target.advisory).read_text(encoding="utf-8"))
    assert summary["status"] == "available"
    assert summary["counts"] == raw["metadata"]["vulnerabilities"]
    assert len(summary["advisories"]) == len(
        {
            via["source"]
            for v in raw["vulnerabilities"].values()
            for via in v["via"]
            if isinstance(via, dict)
        }
    )


def test_advisory_list_deduplicates_objects_and_ignores_string_references(tmp_repo: Path) -> None:
    """T-P5-02"""
    target = Target("demo", "1.0.0", "real", True, "unused", advisory="audit.json")
    counts = dict.fromkeys(("info", "low", "moderate", "high", "critical", "total"), 0)
    item = {
        "source": 42,
        "ghsa": "GHSA-demo",
        "url": "https://example.test",
        "title": "Issue",
        "severity": "high",
        "range": "<2",
    }
    raw = {
        "metadata": {"vulnerabilities": counts},
        "vulnerabilities": {"demo": {"via": [item, "other", item]}},
    }
    (tmp_repo / "audit.json").write_text(json.dumps(raw), encoding="utf-8")
    (tmp_repo / "audit.meta.json").write_text(
        json.dumps({"recorded_at": "2026-11-26T00:00:00Z", "npm_version": "10.9.2"}),
        encoding="utf-8",
    )
    summary = load_summary(tmp_repo, target)
    assert summary["advisories"] == [
        {
            "source_id": 42,
            "ghsa": "GHSA-demo",
            "url": "https://example.test",
            "title": "Issue",
            "severity": "high",
            "range": "<2",
            "package": "demo",
        }
    ]
    assert summary["recorded_at"] == "2026-11-26T00:00:00Z"
    assert summary["npm_version"] == "10.9.2"


def test_unavailable_states(tmp_repo: Path) -> None:
    """T-P5-04 through T-P5-07"""
    controlled = Target("demo", "1.0.0", "controlled", False, "unused")
    target = Target("demo", "1.0.0", "real", True, "unused", advisory="audit.json")
    assert load_summary(tmp_repo, controlled)["reason"] == "not_published"
    assert load_summary(tmp_repo, target)["reason"] == "not_recorded"
    shutil.copy2(AUDIT_FIXTURES / "error-enolock.json", tmp_repo / "audit.json")
    (tmp_repo / "audit.meta.json").write_text(
        json.dumps({"recorded_at": "2026-11-26T00:00:00Z", "npm_version": "10.9.2"}),
        encoding="utf-8",
    )
    error = load_summary(tmp_repo, target)
    assert error["reason"] == "npm_error"
    assert "lockfile" in error["reason_text"]
    shutil.copy2(AUDIT_FIXTURES / "malformed.json", tmp_repo / "audit.json")
    assert load_summary(tmp_repo, target)["reason"] == "malformed"
    shutil.copy2(AUDIT_FIXTURES / "zero-vulnerabilities.json", tmp_repo / "audit.json")
    zero = load_summary(tmp_repo, target)
    assert zero["status"] == "available"
    assert zero["counts"]["total"] == 0
    assert zero["advisories"] == []
