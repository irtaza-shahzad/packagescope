"""Phase status, completeness and verdict (Phase 3, P3.7)."""

from __future__ import annotations

import itertools

import pytest

from packagescope.analysis import verdict as v
from packagescope.models import ParseStats

MARKS = {"install_start": 1.0, "install_end": 3.5, "use_start": 4.0, "use_end": 4.5}
GOOD = ParseStats(lines=1000, parsed=990, ignored=10)


def phase(name: str = "install", **overrides):
    kwargs = {
        "requested": True,
        "exit_code": 0,
        "marks": MARKS,
        "trace_size": 4096,
        "stats": GOOD,
        "watchdog_fired": False,
    }
    kwargs.update(overrides)
    return v.phase_result(name, **kwargs)


def run_completeness(phases, **overrides):
    kwargs = {
        "collector_ready": True,
        "collector_log_present": True,
        "harness_ended": True,
        "watchdog_fired": False,
    }
    kwargs.update(overrides)
    return v.completeness(phases, **kwargs)


@pytest.mark.parametrize(
    ("overrides", "status", "reasons"),
    [
        ({}, "completed", []),
        ({"requested": False}, "skipped", ["phase_skipped:install"]),
        ({"exit_code": None, "marks": {}}, "not_run", ["install_not_run"]),
        ({"exit_code": 124}, "timed_out", ["install_timed_out"]),
        ({"exit_code": 137}, "timed_out", ["install_timed_out"]),
        (
            {"exit_code": None, "marks": {"install_start": 1.0}, "watchdog_fired": True},
            "timed_out",
            ["install_timed_out"],
        ),
        ({"exit_code": None}, "error", ["install_error"]),
        ({"exit_code": 1}, "failed", ["install_failed"]),
        ({"trace_size": None}, "error", ["install_error", "trace_missing:install"]),
        ({"trace_size": 0}, "error", ["install_error", "trace_missing:install"]),
        ({"stats": None}, "error", ["install_error", "trace_unparseable:install"]),
        (
            {"stats": ParseStats(lines=100, parsed=99, unparsed=1)},
            "error",
            ["install_error", "trace_unparseable:install"],
        ),
    ],
)
def test_phase_status_table(overrides, status, reasons):
    """T-P3-08"""
    result = phase(**overrides)
    assert result.status == status
    assert result.reasons == reasons


def test_phase_details_and_use_not_run_reasons():
    """T-P3-08"""
    result = phase("install")
    assert result.duration_s == 2.5
    assert result.trace_file == "raw/install.trace"
    assert result.to_dict()["parse"]["lines"] == 1000
    just_below = phase(stats=ParseStats(lines=1000, parsed=991, unparsed=9))
    assert just_below.status == "completed"
    skipped_install = {"use_skipped_install_failed": 2.0}
    assert phase("use", exit_code=None, marks=skipped_install).reasons == [
        "use_not_run_install_failed"
    ]
    no_script = {"use_skipped_no_usage_script": 2.0}
    assert phase("use", exit_code=None, marks=no_script).reasons == ["use_not_run_no_usage_script"]


def test_completeness_truth_table():
    """T-P3-08"""
    both = [phase("install"), phase("use")]
    assert run_completeness(both) == v.Completeness("complete", [])
    partial = run_completeness([phase("install"), phase("use", requested=False)])
    assert partial == v.Completeness("partial", ["phase_skipped:use"])
    nothing = run_completeness([phase(requested=False), phase("use", requested=False)])
    assert nothing.value == "incomplete"
    timed_out = run_completeness([phase("install"), phase("use", exit_code=124)])
    assert timed_out == v.Completeness("incomplete", ["use_timed_out"])
    failed = run_completeness([phase("install"), phase("use", exit_code=1)])
    assert failed == v.Completeness("incomplete", ["use_failed"])
    assert run_completeness(both, collector_ready=False).reasons == ["collector_unavailable"]
    assert run_completeness(both, collector_log_present=False).reasons == ["collector_unavailable"]
    assert run_completeness(both, watchdog_fired=True) == v.Completeness(
        "incomplete", ["watchdog_fired"]
    )
    assert run_completeness(both, harness_ended=False) == v.Completeness(
        "incomplete", ["harness_incomplete"]
    )
    skipped_and_broken = run_completeness(
        [phase("install"), phase("use", requested=False)], harness_ended=False
    )
    assert skipped_and_broken.value == "incomplete"


PHASE_VARIANTS = [
    {},
    {"requested": False},
    {"exit_code": None, "marks": {}},
    {"exit_code": 124},
    {"exit_code": 1},
    {"exit_code": None},
    {"trace_size": None},
    {"stats": ParseStats(lines=10, parsed=9, unparsed=1)},
]


def test_no_violations_requires_a_complete_run_exhaustively():
    """T-P3-09: NO_VIOLATIONS_OBSERVED only for complete runs without findings."""
    flags = list(itertools.product([True, False], repeat=4))
    checked = 0
    for install, use in itertools.product(PHASE_VARIANTS, repeat=2):
        phases = [phase("install", **install), phase("use", **use)]
        all_ok = all(p.status == "completed" for p in phases)
        for ready, log, ended, watchdog in flags:
            result = run_completeness(
                phases,
                collector_ready=ready,
                collector_log_present=log,
                harness_ended=ended,
                watchdog_fired=watchdog,
            )
            healthy = ready and log and ended and not watchdog
            assert (result.value == "complete") == (all_ok and healthy)
            if result.value != "complete":
                assert result.reasons
            for findings in (0, 1, 7):
                verdict = v.verdict(findings, result.value)
                if findings:
                    assert verdict == v.REVIEW_REQUIRED
                elif result.value == "complete":
                    assert verdict == v.NO_VIOLATIONS_OBSERVED
                else:
                    assert verdict == v.INCONCLUSIVE
                checked += 1
    assert checked == len(PHASE_VARIANTS) ** 2 * len(flags) * 3


def test_exit_codes_and_texts():
    """T-P3-09"""
    assert v.exit_code(v.NO_VIOLATIONS_OBSERVED) == 0
    assert v.exit_code(v.REVIEW_REQUIRED) == 1
    assert v.exit_code(v.INCONCLUSIVE) == 3
    assert v.verdict(0, "partial") == v.INCONCLUSIVE
    assert "not a certification" in v.VERDICT_TEXT[v.NO_VIOLATIONS_OBSERVED]
    for value in v.EXIT_CODES:
        assert not any(word in value.lower() for word in ("safe", "clean", "secure"))
    assert v.reason_text("phase_skipped:use") == "The use phase was not requested (--phases)."
    assert "install" in v.reason_text("trace_missing:install")
    assert "1 %" in v.reason_text("trace_unparseable:use")
    assert v.reason_text("use_timed_out").startswith("The use phase reached its time limit")
    assert v.reason_text("unknown_code") == "unknown_code"
    for code in v.REASON_TEXT:
        assert v.reason_text(code).isascii()
