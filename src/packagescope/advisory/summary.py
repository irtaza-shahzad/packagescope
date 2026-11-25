"""Read recorded npm audit v2 reports without network access."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from packagescope.catalog import Target

logger = logging.getLogger(__name__)
REASONS = {
    "not_published": "package is not published to the npm registry",
    "not_recorded": "no npm audit result has been recorded for this version",
    "npm_error": "npm audit reported an error",
    "malformed": "recorded npm audit result is malformed",
}
SEVERITIES = ("info", "low", "moderate", "high", "critical", "total")


def unavailable(reason: str, reason_text: str | None = None) -> dict[str, Any]:
    """A reasoned unavailable result; never present missing data as zero advisories."""
    return {
        "status": "unavailable",
        "reason": reason,
        "reason_text": reason_text or REASONS[reason],
        "counts": None,
        "advisories": [],
    }


def _summarize(data: dict[str, Any], target: Target, metadata: dict[str, Any]) -> dict[str, Any]:
    if "error" in data:
        error = data["error"]
        detail = error.get("summary") if isinstance(error, dict) else str(error)
        return unavailable("npm_error", str(detail or REASONS["npm_error"]))
    counts = (data.get("metadata") or {}).get("vulnerabilities")
    vulnerabilities = data.get("vulnerabilities")
    if (
        not isinstance(counts, dict)
        or not all(isinstance(counts.get(key), int) for key in SEVERITIES)
        or not isinstance(vulnerabilities, dict)
    ):
        return unavailable("malformed")
    advisories: dict[str, dict[str, Any]] = {}
    for package, vulnerability in sorted(vulnerabilities.items()):
        if not isinstance(vulnerability, dict) or not isinstance(vulnerability.get("via"), list):
            return unavailable("malformed")
        for via in vulnerability["via"]:
            if isinstance(via, str):
                continue
            if not isinstance(via, dict) or "source" not in via:
                return unavailable("malformed")
            source_id = via["source"]
            key = str(source_id)
            url = via.get("url")
            ghsa = via.get("ghsa")
            if not ghsa and isinstance(url, str):
                suffix = url.rstrip("/").rsplit("/", 1)[-1]
                ghsa = suffix if suffix.startswith("GHSA-") else None
            advisories[key] = {
                "source_id": source_id,
                "ghsa": ghsa,
                "url": url,
                "title": via.get("title"),
                "severity": via.get("severity"),
                "range": via.get("range"),
                "package": package,
            }
    return {
        "status": "available",
        "reason": None,
        "source": "npm audit",
        "raw_file": target.advisory,
        "recorded_at": metadata["recorded_at"],
        "npm_version": metadata["npm_version"],
        "counts": counts,
        "advisories": [advisories[key] for key in sorted(advisories)],
        "counts_semantics": "package-level counts copied from npm audit metadata.vulnerabilities",
    }


def load_summary(repo_root: Path, target: Target) -> dict[str, Any]:
    """Load one catalog target's snapshot; invalid or missing files remain explicit."""
    if not target.registry:
        return unavailable("not_published")
    if not target.advisory:
        return unavailable("not_recorded")
    path = repo_root / target.advisory
    if not path.is_file():
        return unavailable("not_recorded")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        metadata = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(metadata, dict):
            return unavailable("malformed")
        if not isinstance(metadata.get("recorded_at"), str) or not isinstance(
            metadata.get("npm_version"), str
        ):
            return unavailable("malformed")
        return _summarize(data, target, metadata)
    except FileNotFoundError:
        return unavailable("not_recorded")
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        logger.warning("cannot read advisory snapshot for %s: %s", target.spec, exc)
        return unavailable("malformed")
