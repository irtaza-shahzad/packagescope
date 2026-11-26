"""Render scan evidence to Markdown without letting package text change document structure."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlsplit

logger = logging.getLogger(__name__)
BACKTICKS = re.compile(r"`+")
PHASE_ORDER = {"install": 0, "use": 1, "unknown": 2}


def _fence(value: str, minimum: int) -> str:
    longest = max((len(match.group()) for match in BACKTICKS.finditer(value)), default=0)
    return "`" * max(minimum, longest + 1)


def code(value: Any) -> str:
    """Use a delimiter longer than every backtick run in untrusted inline text."""
    text = str(value).replace("\r", " ").replace("\n", " ")
    fence = _fence(text, 1)
    if text.startswith("`") or text.endswith("`"):
        return f"{fence} {text} {fence}"
    return f"{fence}{text}{fence}"


def block(value: Any) -> str:
    """Fence raw evidence with a delimiter that cannot occur inside it."""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    fence = _fence(text, 3)
    return f"{fence}\n{text}\n{fence}"


def _cell(value: Any) -> str:
    return code(value).replace("|", "\\|")


def _table(headers: tuple[str, ...], rows: list[tuple[Any, ...]]) -> list[str]:
    result = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    result.extend("| " + " | ".join(_cell(value) for value in row) + " |" for row in rows)
    return result


def _process(finding: dict[str, Any]) -> str:
    process = finding.get("process") or {}
    argv = process.get("argv") or []
    return " ".join(map(str, argv)) or str(process.get("exe") or "unknown")


def _seconds(value: Any) -> str:
    return "?" if value is None else f"{float(value):.2f}"


def _advisories(lines: list[str], advisory: dict[str, Any]) -> None:
    lines.extend(["## Known advisories", ""])
    if advisory.get("status") != "available":
        lines.extend(
            [
                f"Status: **UNAVAILABLE** ({code(advisory.get('reason') or 'unknown')}).",
                "",
                code(advisory.get("reason_text") or "No recorded npm audit result."),
                "",
            ]
        )
        return
    lines.extend(
        [
            "Status: **AVAILABLE** (recorded " + code(advisory.get("recorded_at")) + ").",
            "",
            "Source: "
            + code(advisory.get("source"))
            + "; npm "
            + code(advisory.get("npm_version")),
            "",
            "Counts are vulnerable packages by highest severity, copied from npm audit metadata.",
            "",
        ]
    )
    counts = advisory.get("counts") or {}
    lines.extend(
        _table(
            ("Info", "Low", "Moderate", "High", "Critical", "Total"),
            [
                tuple(
                    counts.get(level, 0)
                    for level in ("info", "low", "moderate", "high", "critical", "total")
                )
            ],
        )
    )
    lines.append("")
    advisories = advisory.get("advisories") or []
    if advisories:
        lines.extend(
            _table(
                ("Severity", "Advisory", "Package", "Affected range", "URL"),
                [
                    (
                        item.get("severity"),
                        item.get("title"),
                        item.get("package"),
                        item.get("range"),
                        item.get("url"),
                    )
                    for item in advisories
                ],
            )
        )
    else:
        lines.append("No advisories in this recorded audit result.")
    lines.append("")


def _findings(lines: list[str], findings: list[dict[str, Any]], completeness: str) -> None:
    lines.extend(["## Findings", ""])
    if not findings:
        if completeness == "complete":
            lines.extend(["No rule violations observed in this completed test.", ""])
        else:
            lines.extend(
                ["No findings recorded before the test stopped; absence is inconclusive.", ""]
            )
        return
    lines.extend(
        _table(
            ("ID", "Severity", "Rule", "Phase", "Time", "Target", "Process"),
            [
                (
                    f["id"],
                    f["severity"],
                    f["rule_id"],
                    f["phase"],
                    f"+{_seconds(f['first_t_rel_s'])}s",
                    f["target"],
                    _process(f),
                )
                for f in findings
            ],
        )
    )
    lines.append("")
    for finding in findings:
        lines.extend(
            [
                "### " + code(finding["id"]) + " " + code(finding["title"]),
                "",
                "Rule "
                + code(finding["rule_id"])
                + "; severity "
                + code(finding["severity"])
                + "; phase "
                + code(finding["phase"])
                + "; first seen "
                + code(f"+{_seconds(finding['first_t_rel_s'])}s")
                + ".",
                "",
                code(finding["description"]),
                "",
            ]
        )
        for evidence in finding.get("evidence") or []:
            location = f"{evidence.get('file', '?')}:{evidence.get('line', '?')}"
            lines.extend(
                [
                    "Evidence " + code(location) + " (" + code(evidence.get("outcome")) + "):",
                    "",
                    block(evidence.get("raw", "")),
                    "",
                ]
            )


def _network(lines: list[str], network: dict[str, Any]) -> None:
    lines.extend(["## Network attempts", ""])
    attempts = network.get("attempts") or []
    if attempts:
        lines.extend(
            _table(
                ("Phase", "Endpoint", "Outcome", "Count"),
                [
                    (a.get("phase"), a.get("target"), a.get("outcome"), a.get("count"))
                    for a in attempts
                ],
            )
        )
    else:
        lines.append("No network attempts were observed.")
    lines.extend(["", "## Confirmed deliveries", ""])
    if not network.get("collector_available"):
        lines.extend(["Collector evidence unavailable; delivery cannot be assessed.", ""])
        return
    deliveries = network.get("deliveries") or []
    if deliveries:
        lines.extend(
            _table(
                ("Phase", "Method", "Path", "Bytes", "Canary delivered"),
                [
                    (
                        d.get("phase"),
                        d.get("method"),
                        d.get("path"),
                        d.get("bytes"),
                        d.get("canary_delivered"),
                    )
                    for d in deliveries
                ],
            )
        )
    else:
        lines.append("No requests reached the local collector.")
    lines.append("")


def _actions(lines: list[str], actions: list[dict[str, Any]]) -> None:
    lines.extend(["## Observed actions by phase", ""])
    ordered = sorted(
        actions,
        key=lambda a: (
            PHASE_ORDER.get(a.get("phase"), 9),
            a.get("first_t_rel_s") or 0,
            a.get("signature", ""),
        ),
    )
    if ordered:
        lines.extend(
            _table(
                ("Phase", "Time", "Action", "Target", "Count", "Rule IDs"),
                [
                    (
                        a.get("phase"),
                        f"+{_seconds(a.get('first_t_rel_s'))}s",
                        a.get("action"),
                        a.get("target"),
                        a.get("count"),
                        ", ".join(a.get("rule_ids") or []),
                    )
                    for a in ordered
                ],
            )
        )
    else:
        lines.append("No actions were recorded.")
    lines.append("")


def _phases(lines: list[str], report: dict[str, Any]) -> None:
    lines.extend(["## Phases and completeness", ""])
    lines.extend(
        _table(
            ("Phase", "Status", "Exit", "Duration (s)", "Trace", "Parsed", "Unparsed"),
            [
                (
                    p.get("phase"),
                    p.get("status"),
                    p.get("exit_code"),
                    _seconds(p.get("duration_s")),
                    p.get("trace_file"),
                    (p.get("parse") or {}).get("parsed", "?"),
                    (p.get("parse") or {}).get("unparsed", "?"),
                )
                for p in report.get("phases") or []
            ],
        )
    )
    lines.extend(["", "Completeness: " + code(report.get("completeness")) + ".", ""])


def _coverage(lines: list[str], coverage: dict[str, Any]) -> None:
    lines.extend(["## Coverage", "", "### Tested", ""])
    lines.extend("- " + code(item) for item in coverage.get("tested") or [])
    lines.extend(["", "### Not tested", ""])
    lines.extend("- " + code(item) for item in coverage.get("not_tested") or [])
    lines.append("")


def _timing(lines: list[str], timing: dict[str, Any]) -> None:
    lines.extend(["## Timing", ""])
    lines.extend(
        _table(
            ("Sandbox (s)", "Install (s)", "Use (s)", "Analysis (s)", "Total (s)"),
            [
                tuple(
                    _seconds(timing.get(key))
                    for key in ("sandbox_s", "install_s", "use_s", "analysis_s", "total_s")
                )
            ],
        )
    )
    lines.append("")


def _reproducibility(
    lines: list[str], report: dict[str, Any], manifest: dict[str, Any] | None
) -> None:
    lines.extend(["## Reproducibility", ""])
    if manifest is None:
        lines.extend(
            ["Run details are in " + code(report.get("manifest_file", "manifest.json")) + ".", ""]
        )
        return
    package = manifest.get("package") or {}
    environment = manifest.get("environment") or {}
    policy = manifest.get("policy") or {}
    limits = manifest.get("limits") or {}
    rows = [
        ("Tarball SHA-256", package.get("sha256")),
        ("Image ID", environment.get("image_id")),
        (
            "Node / npm / strace",
            " / ".join(
                str(environment.get(k)) for k in ("node_version", "npm_version", "strace_version")
            ),
        ),
        ("Policy SHA-256", policy.get("sha256")),
        ("Limits", ", ".join(f"{k}={v}" for k, v in sorted(limits.items()))),
        ("Manifest", report.get("manifest_file", "manifest.json")),
    ]
    lines.extend(_table(("Field", "Value"), rows))
    lines.append("")


def render_scan(report: dict[str, Any], manifest: dict[str, Any] | None = None) -> str:
    """Render one scan report with the section order in DATA-CONTRACTS section 9."""
    package = report.get("package") or {}
    spec = f"{package.get('name', '?')}@{package.get('version', '?')}"
    lines = [
        "# PackageScope report - " + code(spec),
        "",
        "Run ID: " + code(report.get("run_id")),
        "",
        "Generated: " + code(report.get("generated_at")),
        "",
        "> **Verdict: "
        + code(report.get("verdict"))
        + "** ("
        + code(report.get("completeness"))
        + ")",
        ">",
        "> " + code(report.get("verdict_text")),
        "",
    ]
    reasons = report.get("incompleteness_reasons") or []
    if reasons:
        lines.extend(["> **INCONCLUSIVE: this test did not finish.**", ""])
        texts = report.get("incompleteness_texts") or {}
        lines.extend(
            "- " + code(reason) + ": " + code(texts.get(reason, reason)) for reason in reasons
        )
        lines.append("")
    lines.extend([code(report.get("headline")), ""])
    _advisories(lines, report.get("advisory") or {})
    _findings(lines, report.get("findings") or [], report.get("completeness", "incomplete"))
    _network(lines, report.get("network") or {})
    _actions(lines, report.get("observed_actions") or [])
    _phases(lines, report)
    _coverage(lines, report.get("coverage") or {})
    _timing(lines, report.get("timing") or {})
    _reproducibility(lines, report, manifest)
    lines.extend(["## Disclaimer", "", code(report.get("disclaimer")), ""])
    return "\n".join(lines).rstrip() + "\n"


def write_scan(path: Path, report: dict[str, Any], manifest: dict[str, Any] | None = None) -> Path:
    """Write deterministic UTF-8 Markdown for a scan."""
    path.write_text(render_scan(report, manifest), encoding="utf-8", newline="\n")
    logger.info("wrote Markdown report %s", path)
    return path


def _comparison_actions(lines: list[str], heading: str, actions: list[dict[str, Any]]) -> None:
    lines.extend([f"## {heading}", ""])
    if not actions:
        lines.extend(["None observed.", ""])
        return
    lines.extend(
        _table(
            ("Action", "Old phases", "New phases", "Rules"),
            [
                (
                    item.get("signature"),
                    ", ".join(item.get("old_phases") or []),
                    ", ".join(item.get("new_phases") or []),
                    ", ".join(item.get("rule_ids") or []),
                )
                for item in actions
            ],
        )
    )
    lines.append("")


def _comparison_findings(lines: list[str], changes: dict[str, Any]) -> None:
    lines.extend(["## Findings delta", ""])
    for key, title in (
        ("new", "New"),
        ("resolved", "Resolved"),
        ("persisting", "Persisting"),
        ("not_observed_incomplete", "Not observed because the new run was incomplete"),
    ):
        lines.extend([f"### {title}", ""])
        items = changes.get(key) or []
        if items:
            lines.extend(
                _table(
                    ("ID", "Severity", "Rule", "Phase", "Target", "Title"),
                    [
                        (
                            item.get("id"),
                            item.get("severity"),
                            item.get("rule_id"),
                            item.get("phase"),
                            item.get("target"),
                            item.get("title"),
                        )
                        for item in items
                    ],
                )
            )
        else:
            lines.append("None.")
        lines.append("")


def render_comparison(comparison: dict[str, Any], links: dict[str, str] | None = None) -> str:
    """Render a comparison with explicit inconclusive and not-observed categories."""
    old, new = comparison["old"], comparison["new"]
    changes = comparison["changes"]
    lines = [
        "# PackageScope comparison - "
        + code(comparison["package"])
        + " "
        + code(old["version"])
        + " to "
        + code(new["version"]),
        "",
        "Generated: " + code(comparison.get("generated_at")),
        "",
        "> **Status: " + code(comparison["comparison_status"]) + "**",
        ">",
        "> " + code(comparison["headline"]),
        "",
    ]
    for reason in comparison.get("inconclusive_reasons") or []:
        lines.extend(["Reason: " + code(reason), ""])
    for warning in comparison.get("warnings") or []:
        lines.extend(["Warning: " + code(warning), ""])
    lines.extend(
        [
            "## Verdict change",
            "",
            code(comparison["verdict_change"]["from"])
            + " to "
            + code(comparison["verdict_change"]["to"]),
            "",
        ]
    )
    _comparison_actions(lines, "Added actions", changes.get("added") or [])
    _comparison_actions(lines, "Phase-changed actions", changes.get("phase_changed") or [])
    _comparison_actions(lines, "Removed actions", changes.get("removed") or [])
    _comparison_actions(
        lines,
        "Not observed because the new run was incomplete",
        changes.get("not_observed_incomplete") or [],
    )
    _comparison_findings(lines, comparison.get("findings_delta") or {})
    delta = comparison.get("advisory_delta") or {}
    lines.extend(["## Advisory delta", ""])
    lines.extend(
        _table(
            ("Side", "Status", "Counts"),
            [
                (
                    side.title(),
                    (delta.get(side) or {}).get("status"),
                    (delta.get(side) or {}).get("counts"),
                )
                for side in ("old", "new")
            ],
        )
    )
    for key, heading in (
        ("new_advisories", "New advisories"),
        ("resolved_advisories", "Resolved advisories"),
    ):
        lines.extend(["", "### " + heading, ""])
        items = delta.get(key) or []
        if items:
            lines.extend(
                _table(
                    ("ID", "Severity", "Advisory", "Package"),
                    [
                        (
                            item.get("ghsa") or item.get("source_id"),
                            item.get("severity"),
                            item.get("title"),
                            item.get("package"),
                        )
                        for item in items
                    ],
                )
            )
        else:
            lines.append("None recorded.")
    lifecycle = comparison.get("lifecycle_scripts") or {}
    lines.extend(["", "## Lifecycle scripts", ""])
    for side in ("old", "new"):
        value = lifecycle.get(side)
        lines.extend(
            [
                side.title()
                + ": "
                + (code(", ".join(value)) if value is not None else "unavailable"),
                "",
            ]
        )
    lines.extend(["## Scan reports", ""])
    for side in ("old", "new"):
        target = (links or {}).get(side)
        if (
            target
            and not urlsplit(target).scheme
            and not target.startswith("//")
            and "\\" not in target
        ):
            lines.append(f"- {side.title()}: [scan report](<{quote(target, safe='/._-')}>)")
        else:
            lines.append("- " + side.title() + " run: " + code(comparison[side]["run_dir"]))
    lines.extend(
        [
            "",
            "## Disclaimer",
            "",
            "Observed differences cover only the exercised "
            "functions and completed phases. PackageScope does not certify packages as safe.",
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def write_comparison(
    path: Path, comparison: dict[str, Any], links: dict[str, str] | None = None
) -> Path:
    """Write deterministic UTF-8 Markdown for a comparison."""
    path.write_text(render_comparison(comparison, links), encoding="utf-8", newline="\n")
    logger.info("wrote Markdown comparison %s", path)
    return path
