"""Version comparison by action signature (Phase 4, P4.1-P4.4)."""

from __future__ import annotations

from pathlib import Path

import pytest

from packagescope.analysis import compare as cmp

CREDS = "file:read:/home/sandbox/.aws/credentials"
UNAME = "process:exec:/usr/bin/uname"
SH = "process:exec:/usr/bin/sh"
NODE = "process:exec:/usr/local/bin/node"
NPM = "process:exec:/usr/local/bin/npm"
NETS = [
    "network:connect:203.0.113.10:80",
    "network:connect:collector:8080",
    "network:connect:dns-resolver:53",
]
BENIGN = [(NPM, "install", []), (NODE, "install", []), (NODE, "use", [])]
FINDINGS = [
    ("PS-R1", "high", "/home/sandbox/.aws/credentials"),
    ("PS-R4", "high", "collector:8080"),
    ("PS-R5", "high", "/home/sandbox/.aws/credentials"),
    ("PS-R3", "medium", "/usr/bin/uname"),
    ("PS-R2", "medium", "203.0.113.10:80"),
    ("PS-R2", "medium", "collector:8080"),
    ("PS-R2", "medium", "dns-resolver:53"),
]


def payload(phase: str) -> list[tuple[str, str, list[str]]]:
    actions = [(CREDS, phase, ["PS-R1", "PS-R5"]), (UNAME, phase, ["PS-R3"])]
    actions += [(net, phase, ["PS-R2"]) for net in NETS]
    if phase == "install":
        actions.append((SH, "install", []))
    return actions


def scan(
    version: str,
    actions: list[tuple[str, str, list[str]]],
    findings: list[tuple[str, str, str, str]] | None = None,
    *,
    completeness: str = "complete",
    reasons: list[str] | None = None,
) -> cmp.ScanResult:
    findings = findings or []
    if findings:
        verdict = "REVIEW_REQUIRED"
    else:
        verdict = "NO_VIOLATIONS_OBSERVED" if completeness == "complete" else "INCONCLUSIVE"
    report = {
        "report_type": "scan",
        "package": {"name": "datefmt-demo", "version": version, "kind": "controlled"},
        "verdict": verdict,
        "completeness": completeness,
        "incompleteness_reasons": list(reasons or []),
        "observed_actions": [
            {"signature": sig, "phase": phase, "rule_ids": rules, "first_t_rel_s": 0.5}
            for sig, phase, rules in actions
        ],
        "findings": [
            {
                "id": f"F-{i:03d}",
                "rule_id": rule,
                "severity": severity,
                "phase": phase,
                "target": target,
                "title": "t",
            }
            for i, (rule, severity, phase, target) in enumerate(findings, start=1)
        ],
        "advisory": {"status": "unavailable", "counts": None, "advisories": []},
    }
    manifest = {"policy": {"sha256": "abc"}}
    return cmp.ScanResult(Path("no-such-run") / version, report, manifest)


def findings_in(phase: str) -> list[tuple[str, str, str, str]]:
    return [(rule, severity, phase, target) for rule, severity, target in FINDINGS]


V100 = scan("1.0.0", BENIGN)
V110 = scan("1.1.0", BENIGN + payload("install"), findings_in("install"))
V120 = scan("1.2.0", BENIGN + payload("use"), findings_in("use"))


def test_new_signature_is_added_with_its_phases():
    """T-P4-01"""
    result = cmp.compare_scans(V100, V110)
    added = {a["signature"]: a for a in result["changes"]["added"]}
    assert set(added) == {CREDS, UNAME, SH, *NETS}
    assert all(a["new_phases"] == ["install"] for a in added.values())
    assert added[CREDS]["rule_ids"] == ["PS-R1", "PS-R5"]
    assert added[CREDS]["first_t_rel_s"] == {"install": 0.5}
    assert result["changes"]["removed"] == []
    assert result["changes"]["unchanged_count"] == 2
    assert result["comparison_status"] == "conclusive"
    assert result["verdict_change"] == {"from": "NO_VIOLATIONS_OBSERVED", "to": "REVIEW_REQUIRED"}
    assert [f["rule_id"] for f in result["findings_delta"]["new"]][:3] == [
        "PS-R1",
        "PS-R4",
        "PS-R5",
    ]
    assert result["exit_code"] == 1


def test_phase_move_is_phase_changed_not_added_or_removed():
    """T-P4-02"""
    result = cmp.compare_scans(V110, V120)
    changes = result["changes"]
    moved = {c["signature"]: c for c in changes["phase_changed"]}
    assert set(moved) == {CREDS, UNAME, *NETS}
    assert all(
        c["old_phases"] == ["install"] and c["new_phases"] == ["use"] for c in moved.values()
    )
    assert changes["added"] == []
    assert [r["signature"] for r in changes["removed"]] == [SH]
    delta = result["findings_delta"]
    assert len(delta["new"]) == len(delta["resolved"]) == 7
    assert {f["phase"] for f in delta["new"]} == {"use"}
    assert {f["phase"] for f in delta["resolved"]} == {"install"}
    assert delta["persisting"] == []


def test_old_only_signature_is_removed_when_new_run_is_complete():
    """T-P4-03"""
    result = cmp.compare_scans(V110, V100)
    removed = {r["signature"] for r in result["changes"]["removed"]}
    assert removed == {CREDS, UNAME, SH, *NETS}
    assert result["changes"]["not_observed_incomplete"] == []
    assert len(result["findings_delta"]["resolved"]) == 7
    assert result["exit_code"] == 0


def test_incomplete_new_run_makes_comparison_inconclusive():
    """T-P4-04"""
    hung = scan(
        "1.3.0",
        [(NPM, "install", []), (NODE, "install", [])],
        completeness="incomplete",
        reasons=["use_timed_out"],
    )
    result = cmp.compare_scans(V100, hung)
    assert result["comparison_status"] == "inconclusive"
    assert result["inconclusive_reasons"] == ["new:use_timed_out"]
    changes = result["changes"]
    assert changes["removed"] == []
    assert [c["signature"] for c in changes["phase_changed"]] == [NODE]
    assert result["exit_code"] == 3

    from_payload = cmp.compare_scans(V110, hung)
    assert from_payload["changes"]["removed"] == []
    missing = {m["signature"] for m in from_payload["changes"]["not_observed_incomplete"]}
    assert missing == {CREDS, UNAME, SH, *NETS}
    assert from_payload["findings_delta"]["resolved"] == []
    assert len(from_payload["findings_delta"]["not_observed_incomplete"]) == 7
    assert from_payload["exit_code"] == 3


def test_incomplete_old_run_is_also_inconclusive_and_findings_win_exit_code():
    """T-P4-04"""
    old = scan("1.0.0", BENIGN, completeness="incomplete", reasons=["use_failed"])
    result = cmp.compare_scans(old, V110)
    assert result["comparison_status"] == "inconclusive"
    assert result["inconclusive_reasons"] == ["old:use_failed"]
    assert result["exit_code"] == 1


def test_exit_code_rules():
    """T-P4-04"""
    none = {"new": []}
    some = {"new": [{"id": "F-001"}]}
    assert cmp.exit_code("conclusive", none, "NO_VIOLATIONS_OBSERVED") == 0
    assert cmp.exit_code("conclusive", none, "REVIEW_REQUIRED") == 1
    assert cmp.exit_code("conclusive", some, "REVIEW_REQUIRED") == 1
    assert cmp.exit_code("inconclusive", none, "INCONCLUSIVE") == 3
    assert cmp.exit_code("inconclusive", some, "REVIEW_REQUIRED") == 1


@pytest.mark.parametrize(
    ("old", "new", "text"),
    [
        (
            V100,
            V110,
            "1.1.0 introduces 6 new install-time actions, including 3 high-severity findings.",
        ),
        (
            V100,
            V120,
            "1.2.0 introduces 5 new use-time actions, including 3 high-severity "
            "findings; installation behaviour is unchanged.",
        ),
        (V110, V120, "5 actions moved from installation to use; 1 action no longer observed."),
        (V100, scan("1.0.0", BENIGN), "No differences in observed actions."),
    ],
)
def test_headlines(old, new, text):
    """T-P4-10"""
    assert cmp.compare_scans(old, new)["headline"] == text


def test_headline_for_mixed_and_inconclusive_changes():
    """T-P4-10"""
    wider = scan("1.2.0", BENIGN + payload("install") + payload("use"), findings_in("use"))
    text = cmp.compare_scans(V110, wider)["headline"]
    assert text == "5 actions changed phase."
    hung = scan("1.3.0", BENIGN[:2], completeness="incomplete", reasons=["use_timed_out"])
    assert cmp.compare_scans(V110, hung)["headline"] == (
        "Comparison inconclusive (new:use_timed_out): 1 action changed phase; 6 actions not "
        "observed because the run did not complete."
    )


def test_different_packages_and_policy_mismatch():
    """T-P4-09"""
    other = scan("2.0.0", BENIGN)
    other.report["package"]["name"] = "other"
    with pytest.raises(cmp.CompareError, match="different packages"):
        cmp.compare_scans(V100, other)
    changed = scan("1.0.1", BENIGN)
    changed.manifest["policy"]["sha256"] = "def"
    assert cmp.compare_scans(V100, changed)["warnings"] == ["policy_mismatch"]
    assert cmp.compare_scans(V100, V110)["warnings"] == []


def test_advisory_delta_by_id():
    """P4.6: field present; content arrives in Phase 5."""
    old, new = scan("4.17.20", BENIGN), scan("4.17.21", BENIGN)
    old.report["advisory"] = {
        "status": "available",
        "counts": {"total": 1},
        "advisories": [{"ghsa": "GHSA-1", "title": "a"}, {"source_id": 7, "title": "b"}],
    }
    new.report["advisory"] = {
        "status": "available",
        "counts": {"total": 1},
        "advisories": [{"source_id": 7, "title": "b"}, {"ghsa": "GHSA-2", "title": "c"}],
    }
    delta = cmp.compare_scans(old, new)["advisory_delta"]
    assert delta["old"] == {"status": "available", "counts": {"total": 1}}
    assert [a["ghsa"] for a in delta["new_advisories"]] == ["GHSA-2"]
    assert [a["ghsa"] for a in delta["resolved_advisories"]] == ["GHSA-1"]
    placeholder = cmp.compare_scans(V100, V110)["advisory_delta"]
    assert placeholder["new_advisories"] == [] and placeholder["old"]["status"] == "unavailable"


def test_output_is_deterministic(tmp_path):
    """NFR-REP-03: same inputs give byte-identical comparison.json apart from generated_at."""
    from datetime import UTC, datetime

    moment = datetime(2026, 11, 25, tzinfo=UTC)
    a = cmp.write_comparison(tmp_path / "a", cmp.compare_scans(V100, V110, generated_at=moment))
    b = cmp.write_comparison(tmp_path / "b", cmp.compare_scans(V100, V110, generated_at=moment))
    assert a.read_bytes() == b.read_bytes()
    assert cmp.comparison_dir_name("x", "1.0.0", "1.1.0", moment) == (
        "compare-20261125T000000Z-x-1.0.0-to-1.1.0"
    )
