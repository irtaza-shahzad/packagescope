"""Plain-ASCII console summaries built from report dictionaries (CLI-SPEC ``scan``)."""

from __future__ import annotations

from collections import Counter
from typing import Any

LABEL_WIDTH = 14
COMPLETENESS_WORDS = {
    "complete": "test complete",
    "partial": "partial test",
    "incomplete": "test incomplete",
}
PHASE_STATUS_WORDS = {
    "completed": "completed",
    "timed_out": "timed out",
    "failed": "failed",
    "error": "error",
    "not_run": "did not run",
    "skipped": "not requested",
}


def _label(name: str) -> str:
    return f"{name}:".ljust(LABEL_WIDTH)


def _ascii(text: str) -> str:
    return text.encode("ascii", errors="replace").decode("ascii")


def _outcome_words(outcome: str) -> str:
    if outcome.startswith("failed:"):
        return "failed: " + outcome.split(":", 1)[1]
    return outcome.replace("_", " ")


def finding_line(finding: dict[str, Any]) -> str:
    rule = finding["rule_id"]
    target = finding["target"]
    extra = finding.get("extra") or {}
    if rule == "PS-R1":
        actions = "/".join(extra.get("actions") or ["access"])
        text = f"{actions} {target}"
        if not extra.get("succeeded"):
            text += " (failed)"
    elif rule == "PS-R2":
        outcomes = ", ".join(_outcome_words(o) for o in sorted(extra.get("outcomes") or {}))
        text = f"network attempt {target} ({outcomes})"
    elif rule == "PS-R3":
        text = f"unexpected program {target}"
    elif rule == "PS-R4":
        if extra.get("canary_delivered"):
            text = f"delivery to {target} (canary delivered)"
        else:
            text = f"delivery to {target} ({extra.get('requests', 0)} request(s), canary not found)"
    else:
        text = f"read of {target} then network to {', '.join(extra.get('endpoints') or [])}"
    process = finding.get("process")
    if process:
        argv = process.get("argv") or []
        who = " ".join(argv) if argv else (process.get("exe") or f"pid {process.get('pid')}")
        text += f" ({who})"
    severity = f"[{finding['severity'].upper()}]".ljust(9)
    return _ascii(f"  {severity}{rule} {finding['phase']} +{finding['first_t_rel_s']:.2f}s {text}")


def findings_summary(findings: list[dict[str, Any]]) -> str:
    if not findings:
        return "0"
    severities = Counter(f["severity"] for f in findings)
    parts = ", ".join(f"{severities[s]} {s}" for s in ("high", "medium", "low") if severities[s])
    phases = Counter(f["phase"] for f in findings)
    per_phase = ", ".join(f"{p}: {phases.get(p, 0)}" for p in ("install", "use"))
    if phases.get("unknown"):
        per_phase += f", unknown: {phases['unknown']}"
    return f"{len(findings)} ({parts}) - {per_phase}"


def _phases_line(report: dict[str, Any]) -> str:
    parts = []
    for phase in report["phases"]:
        words = PHASE_STATUS_WORDS.get(phase["status"], phase["status"])
        if phase.get("duration_s") is not None and phase["status"] != "skipped":
            words += f" ({phase['duration_s']:.1f} s)"
        parts.append(f"{phase['phase']} {words}")
    return ", ".join(parts)


def _events_line(report: dict[str, Any]) -> str:
    parts = []
    for phase in report["phases"]:
        parse = phase.get("parse") or {}
        if parse:
            parts.append(
                f"{phase['phase']} {parse.get('lines', 0)} trace lines, "
                f"{parse.get('unparsed', 0)} unparsed"
            )
    return "; ".join(parts) if parts else "no traces"


def _advisory_line(report: dict[str, Any]) -> str:
    advisory = report.get("advisory") or {}
    if advisory.get("status") == "available":
        counts = advisory.get("counts") or {}
        return f"AVAILABLE - {counts.get('total', 0)} vulnerable package(s) reported by npm audit"
    return f"UNAVAILABLE - {advisory.get('reason_text') or advisory.get('reason') or 'unknown'}"


def advisory_summary(spec: str, advisory: dict[str, Any]) -> list[str]:
    """Plain-ASCII detail for the offline `advisory` command."""
    lines = [f"PackageScope advisory: {spec}"]
    if advisory["status"] != "available":
        lines.append(f"{_label('Status')}UNAVAILABLE - {advisory['reason_text']}")
        return [_ascii(line) for line in lines]
    lines.append(f"{_label('Status')}AVAILABLE (recorded {advisory['recorded_at']})")
    lines.append(f"{_label('Source')}npm audit {advisory['npm_version']}")
    counts = advisory["counts"]
    lines.append(
        f"{_label('Counts')}total {counts['total']}; "
        + ", ".join(
            f"{severity} {counts[severity]}"
            for severity in ("critical", "high", "moderate", "low", "info")
        )
    )
    for item in advisory["advisories"]:
        lines.append(
            f"  [{str(item['severity']).upper()}] {item['title']} ({item['range']}) {item['url']}"
        )
    return [_ascii(line) for line in lines]


def _time_line(report: dict[str, Any]) -> str:
    timing = report.get("timing") or {}

    def seconds(key: str) -> str:
        value = timing.get(key)
        return "?" if value is None else f"{value:.1f}"

    return (
        f"{seconds('total_s')} s (sandbox {seconds('sandbox_s')} s, "
        f"analysis {seconds('analysis_s')} s)"
    )


def scan_summary(spec: str, report: dict[str, Any], report_path: str) -> list[str]:
    completeness = COMPLETENESS_WORDS.get(report["completeness"], report["completeness"])
    lines = [
        f"PackageScope scan: {spec}  (run {report['run_id']})",
        f"{_label('Verdict')}{report['verdict']}  ({completeness})",
    ]
    texts = report.get("incompleteness_texts") or {}
    for code in report.get("incompleteness_reasons") or []:
        if code.startswith("phase_skipped:") and report["completeness"] == "partial":
            lines.append(f"{_label('Note')}{texts.get(code, code)}")
        else:
            lines.append(f"{_label('Reason')}{code} - {texts.get(code, code)}")
    lines.append(f"{_label('Advisories')}{_advisory_line(report)}")
    lines.append(f"{_label('Findings')}{findings_summary(report['findings'])}")
    lines.extend(finding_line(f) for f in report["findings"])
    lines.append(f"{_label('Phases')}{_phases_line(report)}")
    lines.append(f"{_label('Traces')}{_events_line(report)}")
    lines.append(f"{_label('Report')}{report_path}")
    lines.append(f"{_label('Time')}{_time_line(report)}")
    return [_ascii(line) for line in lines]


def quiet_line(spec: str, report: dict[str, Any], report_path: str) -> str:
    return _ascii(
        f"{report['verdict']} {spec} findings={len(report['findings'])} "
        f"completeness={report['completeness']} report={report_path}"
    )


def finding_keys(report: dict[str, Any]) -> frozenset[tuple[str, str, str]]:
    return frozenset((f["rule_id"], f["phase"], f["target"]) for f in report["findings"])


def consistency_line(reports: list[dict[str, Any]]) -> str:
    verdicts = Counter(r["verdict"] for r in reports)
    verdict_text = ", ".join(f"{v} x{n}" for v, n in sorted(verdicts.items()))
    distinct = {finding_keys(r) for r in reports}
    if len(distinct) == 1 and len(verdicts) == 1:
        return (
            f"{_label('Consistency')}consistent across {len(reports)} runs "
            f"({verdict_text}; identical findings)"
        )
    return (
        f"{_label('Consistency')}NOT consistent across {len(reports)} runs "
        f"({verdict_text}; {len(distinct)} distinct finding sets)"
    )


def combined_exit_code(exit_codes: list[int]) -> int:
    """Any REVIEW_REQUIRED wins, then any INCONCLUSIVE; 0 only if every run was 0."""
    if 1 in exit_codes:
        return 1
    if any(code != 0 for code in exit_codes):
        return 3
    return 0


MAX_COMPARE_FINDINGS = 5


def compare_summary(comparison: dict[str, Any], report_path: str) -> list[str]:
    old, new = comparison["old"], comparison["new"]
    changes = comparison["changes"]
    delta = comparison["findings_delta"]
    verdicts = comparison["verdict_change"]
    lines = [
        f"PackageScope compare: {comparison['package']} {old['version']} -> {new['version']}",
        f"{_label('Headline')}{comparison['headline']}",
        f"{_label('Status')}{comparison['comparison_status']}",
    ]
    for code in comparison.get("inconclusive_reasons") or []:
        lines.append(f"{_label('Reason')}{code}")
    for code in comparison.get("warnings") or []:
        lines.append(f"{_label('Warning')}{code} - the two runs used different policy files")
    lines.append(f"{_label('Verdict')}{verdicts['from']} -> {verdicts['to']}")
    counts = (
        f"added {len(changes['added'])}, phase changed {len(changes['phase_changed'])}, "
        f"removed {len(changes['removed'])}, unchanged {changes['unchanged_count']}"
    )
    if changes["not_observed_incomplete"]:
        counts += f", not observed (run incomplete) {len(changes['not_observed_incomplete'])}"
    lines.append(f"{_label('Actions')}{counts}")
    lines.append(f"{_label('New findings')}{findings_summary(delta['new'])}")
    for finding in delta["new"][:MAX_COMPARE_FINDINGS]:
        severity = f"[{finding['severity'].upper()}]".ljust(9)
        lines.append(f"  {severity}{finding['rule_id']} {finding['phase']} {finding['target']}")
    if len(delta["new"]) > MAX_COMPARE_FINDINGS:
        lines.append(f"  ... {len(delta['new']) - MAX_COMPARE_FINDINGS} more in the report")
    lines.append(f"{_label('Resolved')}{len(delta['resolved'])}")
    advisory = comparison.get("advisory_delta") or {}
    before, after = advisory.get("old") or {}, advisory.get("new") or {}
    if before.get("status") == "available" and after.get("status") == "available":
        lines.append(
            f"{_label('Advisories')}{before['counts']['total']} -> {after['counts']['total']} "
            f"vulnerable package(s); {len(advisory.get('new_advisories') or [])} new, "
            f"{len(advisory.get('resolved_advisories') or [])} resolved"
        )
    else:
        lines.append(f"{_label('Advisories')}UNAVAILABLE for one or both versions; delta unknown")
    scripts = comparison.get("lifecycle_scripts") or {}
    if scripts.get("old") is not None and scripts.get("new") is not None:
        added = sorted(set(scripts["new"]) - set(scripts["old"]))
        removed = sorted(set(scripts["old"]) - set(scripts["new"]))
        if added or removed:
            parts = [f"+{s}" for s in added] + [f"-{s}" for s in removed]
            lines.append(f"{_label('Lifecycle')}{' '.join(parts)}")
    lines.append(f"{_label('Report')}{report_path}")
    lines.append(f"{_label('Old run')}{old['run_dir']}")
    lines.append(f"{_label('New run')}{new['run_dir']}")
    return [_ascii(line) for line in lines]


def compare_quiet_line(comparison: dict[str, Any], report_path: str) -> str:
    changes = comparison["changes"]
    new_findings = len(comparison["findings_delta"]["new"])
    return _ascii(
        f"{comparison['comparison_status'].upper()} {comparison['package']} "
        f"{comparison['old']['version']} -> {comparison['new']['version']} "
        f"added={len(changes['added'])} phase_changed={len(changes['phase_changed'])} "
        f"removed={len(changes['removed'])} new_findings={new_findings} report={report_path}"
    )


def list_table(rows: list[dict[str, str]]) -> list[str]:
    columns = ("package", "version", "kind", "scenario", "tarball", "advisory")
    widths = {c: max(len(c), *(len(r[c]) for r in rows)) for c in columns} if rows else {}
    if not rows:
        return ["catalog is empty"]
    header = "  ".join(c.upper().ljust(widths[c]) for c in columns).rstrip()
    lines = [header]
    for row in rows:
        lines.append("  ".join(row[c].ljust(widths[c]) for c in columns).rstrip())
    return [_ascii(line) for line in lines]
