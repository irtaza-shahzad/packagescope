"""Console summary format (CLI-SPEC ``scan``): ASCII only, verdict, findings, report path."""

from __future__ import annotations

from packagescope.report import console


def finding(rule_id: str, severity: str, phase: str, target: str, t: float, extra: dict) -> dict:
    return {
        "rule_id": rule_id,
        "severity": severity,
        "phase": phase,
        "target": target,
        "first_t_rel_s": t,
        "extra": extra,
        "process": {"pid": 32, "exe": "/usr/local/bin/node", "argv": ["node", "lib/setup.js"]},
    }


def report(**overrides) -> dict:
    base = {
        "run_id": "20261125T074507Z-datefmt-demo-1.1.0-4f68",
        "verdict": "REVIEW_REQUIRED",
        "completeness": "complete",
        "incompleteness_reasons": [],
        "incompleteness_texts": {},
        "exit_code": 1,
        "advisory": {
            "status": "unavailable",
            "reason": "not_published",
            "reason_text": "package is not published to the npm registry",
        },
        "findings": [
            finding(
                "PS-R1",
                "high",
                "install",
                "/home/sandbox/.aws/credentials",
                1.234,
                {"actions": ["read"], "succeeded": 1},
            ),
            finding(
                "PS-R2",
                "medium",
                "install",
                "203.0.113.10:80",
                1.3,
                {"outcomes": {"failed:ENETUNREACH": 1}},
            ),
            finding("PS-R4", "high", "use", "collector:8080", 0.4, {"canary_delivered": True}),
        ],
        "phases": [
            {"phase": "install", "status": "completed", "duration_s": 5.31, "parse": {"lines": 9}},
            {"phase": "use", "status": "timed_out", "duration_s": 10.0, "parse": {}},
        ],
        "timing": {"total_s": 12.1, "sandbox_s": 8.2, "analysis_s": 0.4},
    }
    base.update(overrides)
    return base


def test_summary_contains_verdict_findings_and_report_path():
    """T-P3-18"""
    lines = console.scan_summary("datefmt-demo@1.1.0", report(), r"runs\x y\report.json")
    text = "\n".join(lines)
    assert lines[0] == (
        "PackageScope scan: datefmt-demo@1.1.0  (run 20261125T074507Z-datefmt-demo-1.1.0-4f68)"
    )
    assert "Verdict:      REVIEW_REQUIRED  (test complete)" in lines
    assert "Advisories:   UNAVAILABLE - package is not published to the npm registry" in lines
    assert "Findings:     3 (2 high, 1 medium) - install: 2, use: 1" in lines
    assert (
        "  [HIGH]   PS-R1 install +1.23s read /home/sandbox/.aws/credentials (node lib/setup.js)"
        in lines
    )
    assert (
        "  [MEDIUM] PS-R2 install +1.30s network attempt 203.0.113.10:80 (failed: ENETUNREACH) "
        "(node lib/setup.js)" in lines
    )
    assert "Phases:       install completed (5.3 s), use timed out (10.0 s)" in lines
    assert "Report:       runs\\x y\\report.json" in lines
    assert "Time:         12.1 s (sandbox 8.2 s, analysis 0.4 s)" in lines
    assert text.isascii()
    assert "safe" not in text.lower()


def test_incomplete_summary_lists_reasons_and_is_ascii_even_for_odd_input():
    """T-P3-18"""
    data = report(
        verdict="INCONCLUSIVE",
        completeness="incomplete",
        incompleteness_reasons=["use_timed_out"],
        incompleteness_texts={"use_timed_out": "The use phase reached its time limit \u2014 stop."},
        findings=[
            finding(
                "PS-R1",
                "high",
                "use",
                "/home/sandbox/.aws/cr\u00e9dentials",
                0.1,
                {"actions": ["read"], "succeeded": 0},
            )
        ],
    )
    lines = console.scan_summary("datefmt-demo@1.3.0", data, "runs/r/report.json")
    assert "Verdict:      INCONCLUSIVE  (test incomplete)" in lines
    assert "Reason:       use_timed_out - The use phase reached its time limit ? stop." in lines
    assert any(
        line.endswith("/home/sandbox/.aws/cr?dentials (failed) (node lib/setup.js)")
        for line in lines
    )
    assert all(line.isascii() for line in lines)


def test_partial_run_prints_note_and_quiet_line():
    """T-P3-18"""
    data = report(
        verdict="INCONCLUSIVE",
        completeness="partial",
        incompleteness_reasons=["phase_skipped:use"],
        incompleteness_texts={"phase_skipped:use": "The use phase was not requested (--phases)."},
        findings=[],
    )
    lines = console.scan_summary("datefmt-demo@1.0.0", data, "r.json")
    assert "Note:         The use phase was not requested (--phases)." in lines
    assert "Findings:     0" in lines
    assert console.quiet_line("datefmt-demo@1.0.0", data, "r.json") == (
        "INCONCLUSIVE datefmt-demo@1.0.0 findings=0 completeness=partial report=r.json"
    )


def test_consistency_and_combined_exit_codes():
    """T-P3-18"""
    a, b = report(), report()
    assert console.consistency_line([a, b]) == (
        "Consistency:  consistent across 2 runs (REVIEW_REQUIRED x2; identical findings)"
    )
    c = report(findings=a["findings"][:1])
    assert console.consistency_line([a, b, c]) == (
        "Consistency:  NOT consistent across 3 runs (REVIEW_REQUIRED x3; 2 distinct finding sets)"
    )
    assert console.combined_exit_code([0, 0]) == 0
    assert console.combined_exit_code([0, 3]) == 3
    assert console.combined_exit_code([3, 1, 0]) == 1
