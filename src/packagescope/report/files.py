"""Re-render saved JSON reports without invoking the sandbox or npm."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

from packagescope.report import html, markdown

logger = logging.getLogger(__name__)
FORMATS = frozenset({"json", "md", "html"})


class ReportError(ValueError):
    """A saved report or requested output format is unusable."""


def parse_formats(value: str) -> frozenset[str]:
    """Validate the CLI format list; JSON remains mandatory for scans/comparisons."""
    values = [item.strip() for item in value.split(",")]
    if not values or any(item not in FORMATS for item in values):
        raise ReportError(f"invalid --format '{value}': expected a comma list of json,md,html")
    return frozenset(values) | {"json"}


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReportError(f"cannot read {path}: {exc}") from None
    if not isinstance(value, dict):
        raise ReportError(f"{path} must hold a JSON object")
    return value


def _comparison_links(
    report: dict[str, Any], directory: Path, repo_root: Path | None
) -> dict[str, str]:
    links = {}
    for side in ("old", "new"):
        stored = Path(report[side]["run_dir"])
        if stored.is_absolute():
            scan_dir = stored
        elif (directory.parent / stored.name).is_dir():
            scan_dir = directory.parent / stored.name
        elif repo_root is not None:
            scan_dir = repo_root / stored
        elif stored.parts and stored.parts[0] == directory.parent.name:
            scan_dir = directory.parent.parent / stored
        else:
            scan_dir = directory.parent / stored
        relative = os.path.relpath(scan_dir / "report.html", directory).replace("\\", "/")
        links[side] = relative
    return links


def render_directory(
    directory: Path, formats: frozenset[str], repo_root: Path | None = None
) -> list[Path]:
    """Read the saved JSON and write only requested readable formats."""
    scan_path, comparison_path = directory / "report.json", directory / "comparison.json"
    if scan_path.is_file() and not comparison_path.exists():
        report = _read_json(scan_path)
        if report.get("report_type") != "scan":
            raise ReportError(f"{scan_path} is not a scan report")
        manifest_path = directory / "manifest.json"
        manifest = _read_json(manifest_path) if manifest_path.is_file() else None
        rendered = []
        if "md" in formats:
            rendered.append(markdown.write_scan(directory / "report.md", report, manifest))
        if "html" in formats:
            rendered.append(html.write_scan(directory / "report.html", report, manifest))
        return rendered
    if comparison_path.is_file() and not scan_path.exists():
        comparison = _read_json(comparison_path)
        if comparison.get("report_type") != "comparison":
            raise ReportError(f"{comparison_path} is not a comparison report")
        links = _comparison_links(comparison, directory, repo_root)
        rendered = []
        if "md" in formats:
            rendered.append(
                markdown.write_comparison(directory / "comparison.md", comparison, links)
            )
        if "html" in formats:
            rendered.append(html.write_comparison(directory / "comparison.html", comparison, links))
        return rendered
    raise ReportError(f"{directory} must contain exactly one of report.json or comparison.json")
