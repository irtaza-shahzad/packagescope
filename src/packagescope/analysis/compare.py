"""Version comparison of two scan results by action signature (ADR-0007, DATA-CONTRACTS 8)."""

from __future__ import annotations

import json
import logging
import tarfile
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

SCHEMA_VERSION = "1.0"
COMPARISON_FILE = "comparison.json"
PHASE_ORDER = ("install", "use", "unknown")
PHASE_WORDS = {"install": "installation", "use": "use", "unknown": "an unknown phase"}
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2}
LIFECYCLE_SCRIPTS = frozenset(
    {"preinstall", "install", "postinstall", "preprepare", "prepare", "postprepare"}
)
MAX_PACKAGE_JSON_BYTES = 1_000_000


class CompareError(ValueError):
    """Unusable comparison input (missing or mismatched scan results)."""


@dataclass
class ScanResult:
    run_dir: Path
    report: dict[str, Any]
    manifest: dict[str, Any]

    @property
    def name(self) -> str:
        return str(self.report["package"]["name"])

    @property
    def version(self) -> str:
        return str(self.report["package"]["version"])

    @property
    def complete(self) -> bool:
        return self.report.get("completeness") == "complete"


def load_scan(run_dir: Path) -> ScanResult:
    """Read ``report.json`` and ``manifest.json`` of an existing scan run directory."""
    run_dir = run_dir.resolve()
    try:
        report = json.loads((run_dir / "report.json").read_text(encoding="utf-8"))
        manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise CompareError(
            f"{run_dir} is not a scan run directory ({Path(exc.filename).name} missing)"
        ) from None
    except ValueError as exc:
        raise CompareError(f"{run_dir}: unreadable scan result ({exc})") from None
    if report.get("report_type") != "scan":
        raise CompareError(f"{run_dir}/report.json is not a scan report")
    return ScanResult(run_dir, report, manifest)


def lifecycle_scripts(tarball: Path) -> list[str] | None:
    """Lifecycle script names in the tarball's ``package/package.json``.

    The archive is only read on the host: nothing is extracted to disk and nothing is run."""
    try:
        with tarfile.open(tarball, "r:gz") as archive:
            member = archive.getmember("package/package.json")
            if not member.isfile() or member.size > MAX_PACKAGE_JSON_BYTES:
                return None
            handle = archive.extractfile(member)
            if handle is None:
                return None
            data = json.loads(handle.read().decode("utf-8"))
    except (OSError, KeyError, ValueError, tarfile.TarError) as exc:
        logger.warning("cannot read package.json from %s: %s", tarball, exc)
        return None
    scripts = data.get("scripts") if isinstance(data, dict) else None
    if not isinstance(scripts, dict):
        return []
    return sorted(name for name in scripts if name in LIFECYCLE_SCRIPTS)


def _phase_key(phase: str) -> int:
    return PHASE_ORDER.index(phase) if phase in PHASE_ORDER else len(PHASE_ORDER)


def _sorted_phases(phases: set[str]) -> list[str]:
    return sorted(phases, key=_phase_key)


def _signature_map(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for action in report.get("observed_actions") or []:
        entry = out.setdefault(action["signature"], {"phases": set(), "rules": set(), "t": {}})
        entry["phases"].add(action["phase"])
        entry["rules"].update(action.get("rule_ids") or [])
        entry["t"][action["phase"]] = action.get("first_t_rel_s")
    return out


def action_changes(old: ScanResult, new: ScanResult) -> dict[str, Any]:
    before, after = _signature_map(old.report), _signature_map(new.report)
    added, removed, phase_changed, not_observed = [], [], [], []
    unchanged = 0
    for signature in sorted(set(before) | set(after)):
        o, n = before.get(signature), after.get(signature)
        if o is None and n is not None:
            added.append(
                {
                    "signature": signature,
                    "new_phases": _sorted_phases(n["phases"]),
                    "rule_ids": sorted(n["rules"]),
                    "first_t_rel_s": n["t"],
                }
            )
        elif n is None and o is not None:
            item = {
                "signature": signature,
                "old_phases": _sorted_phases(o["phases"]),
                "rule_ids": sorted(o["rules"]),
                "first_t_rel_s": o["t"],
            }
            (removed if new.complete else not_observed).append(item)
        elif o is not None and n is not None:
            if o["phases"] == n["phases"]:
                unchanged += 1
                continue
            phase_changed.append(
                {
                    "signature": signature,
                    "old_phases": _sorted_phases(o["phases"]),
                    "new_phases": _sorted_phases(n["phases"]),
                    "rule_ids": sorted(o["rules"] | n["rules"]),
                }
            )
    return {
        "added": added,
        "removed": removed,
        "phase_changed": phase_changed,
        "not_observed_incomplete": not_observed,
        "unchanged_count": unchanged,
    }


def _finding_key(finding: dict[str, Any]) -> tuple[str, str, str]:
    return (finding["rule_id"], finding["phase"], finding["target"])


def _finding_brief(finding: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": finding["id"],
        "rule_id": finding["rule_id"],
        "severity": finding["severity"],
        "phase": finding["phase"],
        "target": finding["target"],
        "title": finding["title"],
    }


def _finding_sort(finding: dict[str, Any]) -> tuple[Any, ...]:
    return (
        SEVERITY_ORDER.get(finding["severity"], 9),
        _phase_key(finding["phase"]),
        finding["rule_id"],
        finding["target"],
    )


def findings_delta(old: ScanResult, new: ScanResult) -> dict[str, list[dict[str, Any]]]:
    """Identity is (rule_id, phase, target); a phase move shows as new + resolved."""
    before = {_finding_key(f): f for f in old.report.get("findings") or []}
    after = {_finding_key(f): f for f in new.report.get("findings") or []}
    gone = [f for k, f in before.items() if k not in after]
    return {
        "new": [
            _finding_brief(f)
            for f in sorted((f for k, f in after.items() if k not in before), key=_finding_sort)
        ],
        "resolved": [_finding_brief(f) for f in sorted(gone, key=_finding_sort)]
        if new.complete
        else [],
        "persisting": [
            _finding_brief(f)
            for f in sorted((f for k, f in after.items() if k in before), key=_finding_sort)
        ],
        "not_observed_incomplete": []
        if new.complete
        else [_finding_brief(f) for f in sorted(gone, key=_finding_sort)],
    }


def _advisory_key(advisory: dict[str, Any]) -> str:
    return str(advisory.get("ghsa") or advisory.get("source_id") or advisory.get("title"))


def advisory_delta(old: ScanResult, new: ScanResult) -> dict[str, Any]:
    a = old.report.get("advisory") or {}
    b = new.report.get("advisory") or {}
    comparable = a.get("status") == "available" and b.get("status") == "available"
    before = {_advisory_key(x): x for x in a.get("advisories") or []} if comparable else {}
    after = {_advisory_key(x): x for x in b.get("advisories") or []} if comparable else {}
    return {
        "old": {"status": a.get("status", "unavailable"), "counts": a.get("counts")},
        "new": {"status": b.get("status", "unavailable"), "counts": b.get("counts")},
        "new_advisories": [after[k] for k in sorted(set(after) - set(before))],
        "resolved_advisories": [before[k] for k in sorted(set(before) - set(after))],
    }


def inconclusive_reasons(old: ScanResult, new: ScanResult) -> list[str]:
    reasons: list[str] = []
    for side, scan in (("old", old), ("new", new)):
        if scan.complete:
            continue
        codes = scan.report.get("incompleteness_reasons") or [scan.report.get("completeness")]
        reasons.extend(f"{side}:{code}" for code in codes)
    return reasons


def exit_code(status: str, delta: dict[str, Any], new_verdict: str) -> int:
    """1 for new findings or a new REVIEW_REQUIRED verdict, else 3 if inconclusive, else 0."""
    if delta["new"] or new_verdict == "REVIEW_REQUIRED":
        return 1
    if status != "conclusive":
        return 3
    return 0


def _plural(count: int, word: str) -> str:
    return f"{count} {word}" + ("" if count == 1 else "s")


def _single_phase(items: list[dict[str, Any]], key: str) -> str | None:
    phases = {tuple(item[key]) for item in items}
    if len(phases) == 1:
        (only,) = phases
        if len(only) == 1:
            return only[0]
    return None


def headline(
    version: str, changes: dict[str, Any], delta: dict[str, Any], status: str, reasons: list[str]
) -> str:
    added, moved, removed = changes["added"], changes["phase_changed"], changes["removed"]
    missing = changes["not_observed_incomplete"]
    clauses: list[str] = []
    if added:
        phase = _single_phase(added, "new_phases")
        kind = f"{phase}-time " if phase in ("install", "use") else ""
        clause = f"{version} introduces {_plural(len(added), f'new {kind}action')}"
        high = sum(1 for f in delta["new"] if f["severity"] == "high")
        if high:
            clause += f", including {_plural(high, 'high-severity finding')}"
        elif delta["new"]:
            clause += f", including {_plural(len(delta['new']), 'new finding')}"
        clauses.append(clause)
    transitions = Counter((tuple(item["old_phases"]), tuple(item["new_phases"])) for item in moved)
    other_moves, simple_moves = 0, 0
    for (before, after), count in sorted(transitions.items(), key=lambda kv: (-kv[1], kv[0])):
        if len(before) == 1 and len(after) == 1:
            simple_moves += count
            clauses.append(
                f"{_plural(count, 'action')} moved from {PHASE_WORDS.get(before[0], before[0])}"
                f" to {PHASE_WORDS.get(after[0], after[0])}"
            )
        else:
            other_moves += count
    if other_moves:
        word = "other action" if simple_moves else "action"
        clauses.append(f"{_plural(other_moves, word)} changed phase")
    if removed:
        clauses.append(f"{_plural(len(removed), 'action')} no longer observed")
    if missing:
        clauses.append(
            f"{_plural(len(missing), 'action')} not observed because the run did not complete"
        )
    install_touched = any(
        "install" in item.get("new_phases", []) or "install" in item.get("old_phases", [])
        for item in [*added, *moved, *removed, *missing]
    )
    if clauses and not install_touched and status == "conclusive":
        clauses[-1] += "; installation behaviour is unchanged"
    if not clauses:
        if delta["new"]:
            text = f"No new observed actions, but {_plural(len(delta['new']), 'new finding')}"
        else:
            text = "No differences in observed actions"
    else:
        text = "; ".join(clauses)
        text = text[0].upper() + text[1:]
    if status != "conclusive":
        text = f"Comparison inconclusive ({', '.join(reasons)}): {text[0].lower()}{text[1:]}"
    return text + "."


def _rel(path: Path, base: Path | None) -> str:
    if base is not None:
        try:
            return path.resolve().relative_to(base.resolve()).as_posix()
        except ValueError:
            pass
    return path.resolve().as_posix()


def _side(scan: ScanResult, base: Path | None) -> dict[str, Any]:
    policy = scan.manifest.get("policy") or {}
    return {
        "version": scan.version,
        "run_dir": _rel(scan.run_dir, base),
        "verdict": scan.report.get("verdict"),
        "completeness": scan.report.get("completeness"),
        "policy_sha256": policy.get("sha256"),
    }


def compare_scans(
    old: ScanResult,
    new: ScanResult,
    *,
    repo_root: Path | None = None,
    generated_at: datetime | None = None,
) -> dict[str, Any]:
    if old.name != new.name:
        raise CompareError(
            f"cannot compare different packages: {old.name}@{old.version} vs "
            f"{new.name}@{new.version}"
        )
    reasons = inconclusive_reasons(old, new)
    status = "inconclusive" if reasons else "conclusive"
    changes = action_changes(old, new)
    delta = findings_delta(old, new)
    old_side, new_side = _side(old, repo_root), _side(new, repo_root)
    warnings = []
    if old_side["policy_sha256"] != new_side["policy_sha256"]:
        warnings.append("policy_mismatch")
    new_verdict = str(new.report.get("verdict"))
    return {
        "schema_version": SCHEMA_VERSION,
        "report_type": "comparison",
        "generated_at": (generated_at or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "package": new.name,
        "old": old_side,
        "new": new_side,
        "comparison_status": status,
        "inconclusive_reasons": reasons,
        "warnings": warnings,
        "headline": headline(new.version, changes, delta, status, reasons),
        "changes": changes,
        "findings_delta": delta,
        "verdict_change": {"from": old.report.get("verdict"), "to": new_verdict},
        "advisory_delta": advisory_delta(old, new),
        "lifecycle_scripts": {
            "old": lifecycle_scripts(old.run_dir / "input" / "package.tgz"),
            "new": lifecycle_scripts(new.run_dir / "input" / "package.tgz"),
        },
        "exit_code": exit_code(status, delta, new_verdict),
    }


def comparison_dir_name(name: str, old: str, new: str, now: datetime | None = None) -> str:
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%dT%H%M%SZ")
    return f"compare-{stamp}-{name}-{old}-to-{new}"


def write_comparison(out_dir: Path, comparison: dict[str, Any]) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / COMPARISON_FILE
    path.write_text(
        json.dumps(comparison, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return path
