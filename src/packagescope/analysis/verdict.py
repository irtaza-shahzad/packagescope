"""Phase status, completeness and verdict (DETECTION-RULES sections 4-6).

Every path that cannot positively establish a completed test ends in ``INCONCLUSIVE`` (or
``REVIEW_REQUIRED`` when findings exist); ``NO_VIOLATIONS_OBSERVED`` needs ``complete``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from packagescope.models import ParseStats

PHASES = ("install", "use")
TIMEOUT_EXIT_CODES = frozenset({124, 137})
MAX_UNPARSED_RATIO = 0.01

REVIEW_REQUIRED = "REVIEW_REQUIRED"
NO_VIOLATIONS_OBSERVED = "NO_VIOLATIONS_OBSERVED"
INCONCLUSIVE = "INCONCLUSIVE"
EXIT_CODES = {NO_VIOLATIONS_OBSERVED: 0, REVIEW_REQUIRED: 1, INCONCLUSIVE: 3}

VERDICT_TEXT = {
    REVIEW_REQUIRED: (
        "Review required: PackageScope observed behaviour that matches its security rules."
    ),
    NO_VIOLATIONS_OBSERVED: (
        "No rule violations observed in this completed test. This is not a certification that "
        "the package is safe."
    ),
    INCONCLUSIVE: "Inconclusive: the test did not complete, so absence of findings means nothing.",
}
INCOMPLETE_WITH_FINDINGS = (
    "Findings were observed before the test stopped; the test did not finish."
)

REASON_TEXT = {
    "install_timed_out": "The installation phase reached its time limit and was stopped.",
    "install_failed": "The installation command failed (non-zero exit code).",
    "install_error": "The installation phase left no usable result (exit code or trace missing).",
    "install_not_run": "The installation phase was requested but never started.",
    "use_timed_out": "The use phase reached its time limit and was stopped.",
    "use_failed": "The usage script failed (non-zero exit code).",
    "use_error": "The use phase left no usable result (exit code or trace missing).",
    "use_not_run": "The use phase was requested but never started.",
    "use_not_run_install_failed": "The use phase did not run because installation failed.",
    "use_not_run_no_usage_script": "The use phase did not run because no usage script exists.",
    "collector_unavailable": (
        "The local collector was not available, so delivery evidence is missing."
    ),
    "watchdog_fired": "The host watchdog stopped the sandbox before it finished.",
    "harness_incomplete": "The sandbox harness did not record a normal end.",
}


def reason_text(code: str) -> str:
    if code.startswith("phase_skipped:"):
        return f"The {code.split(':', 1)[1]} phase was not requested (--phases)."
    if code.startswith("trace_missing:"):
        return f"The {code.split(':', 1)[1]} phase trace file is missing or empty."
    if code.startswith("trace_unparseable:"):
        return f"1 % or more of the {code.split(':', 1)[1]} phase trace could not be parsed."
    return REASON_TEXT.get(code, code)


@dataclass
class PhaseResult:
    phase: str
    status: str
    exit_code: int | None
    duration_s: float | None
    trace_file: str | None
    parse: dict[str, Any] = field(default_factory=dict)
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "duration_s": self.duration_s,
            "exit_code": self.exit_code,
            "parse": dict(self.parse),
            "phase": self.phase,
            "status": self.status,
            "trace_file": self.trace_file,
        }


def phase_result(
    phase: str,
    *,
    requested: bool,
    exit_code: int | None,
    marks: dict[str, float],
    trace_size: int | None,
    stats: ParseStats | None,
    watchdog_fired: bool,
) -> PhaseResult:
    """``trace_size`` is the byte size of ``raw/<phase>.trace`` (None if missing)."""
    start = marks.get(f"{phase}_start")
    end = marks.get(f"{phase}_end")
    duration = round(end - start, 3) if start is not None and end is not None else None
    trace_file = f"raw/{phase}.trace" if trace_size is not None else None
    parse = stats.to_dict() if stats is not None else {}
    result = PhaseResult(phase, "completed", exit_code, duration, trace_file, parse)

    if not requested:
        result.status = "skipped"
        result.reasons = [f"phase_skipped:{phase}"]
        return result
    if start is None and exit_code is None:
        result.status = "not_run"
        if phase == "use" and "use_skipped_install_failed" in marks:
            result.reasons = ["use_not_run_install_failed"]
        elif phase == "use" and "use_skipped_no_usage_script" in marks:
            result.reasons = ["use_not_run_no_usage_script"]
        else:
            result.reasons = [f"{phase}_not_run"]
        return result
    if (exit_code in TIMEOUT_EXIT_CODES) or (watchdog_fired and end is None):
        result.status = "timed_out"
        result.reasons = [f"{phase}_timed_out"]
        return result
    if exit_code is None:
        result.status = "error"
        result.reasons = [f"{phase}_error"]
        return result
    if exit_code != 0:
        result.status = "failed"
        result.reasons = [f"{phase}_failed"]
        return result
    if not trace_size:
        result.status = "error"
        result.reasons = [f"{phase}_error", f"trace_missing:{phase}"]
        return result
    if stats is None or stats.unparsed_ratio >= MAX_UNPARSED_RATIO:
        result.status = "error"
        result.reasons = [f"{phase}_error", f"trace_unparseable:{phase}"]
        return result
    return result


@dataclass
class Completeness:
    value: str
    reasons: list[str]


def completeness(
    phases: list[PhaseResult],
    *,
    collector_ready: bool,
    collector_log_present: bool,
    harness_ended: bool,
    watchdog_fired: bool,
) -> Completeness:
    reasons: list[str] = []
    for result in phases:
        reasons.extend(result.reasons)
    run_problems: list[str] = []
    if not (collector_ready and collector_log_present):
        run_problems.append("collector_unavailable")
    if watchdog_fired:
        run_problems.append("watchdog_fired")
    if not harness_ended:
        run_problems.append("harness_incomplete")
    reasons.extend(run_problems)

    requested = [p for p in phases if p.status != "skipped"]
    all_requested_completed = bool(requested) and all(p.status == "completed" for p in requested)
    if not all_requested_completed or run_problems:
        return Completeness("incomplete", reasons)
    if any(p.status == "skipped" for p in phases):
        return Completeness("partial", reasons)
    return Completeness("complete", reasons)


def verdict(findings_count: int, completeness_value: str) -> str:
    if findings_count > 0:
        return REVIEW_REQUIRED
    if completeness_value == "complete":
        return NO_VIOLATIONS_OBSERVED
    return INCONCLUSIVE


def exit_code(verdict_value: str) -> int:
    return EXIT_CODES[verdict_value]
