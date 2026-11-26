"""Render self-contained, escaped scan and comparison reports."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from jinja2 import Environment, FileSystemLoader

logger = logging.getLogger(__name__)
TEMPLATE_DIR = Path(__file__).parent / "templates"


def _advisory_url(value: Any) -> str | None:
    """Only HTTPS advisory links may become hyperlinks in untrusted audit data."""
    if not isinstance(value, str):
        return None
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        return None
    return value


def _relative_link(value: Any) -> str | None:
    """Keep comparison links local even if a saved JSON file was edited."""
    if not isinstance(value, str) or value.startswith("//") or "\\" in value:
        return None
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc:
        return None
    return value


def _environment() -> Environment:
    environment = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    environment.filters["advisory_url"] = _advisory_url
    environment.filters["relative_link"] = _relative_link
    return environment


def render_scan(report: dict[str, Any], manifest: dict[str, Any] | None = None) -> str:
    """Render a scan to standalone HTML with escaped package-controlled text."""
    template = _environment().get_template("report.html.j2")
    return template.render(report=report, manifest=manifest) + "\n"


def write_scan(path: Path, report: dict[str, Any], manifest: dict[str, Any] | None = None) -> Path:
    """Write a standalone HTML scan report."""
    path.write_text(render_scan(report, manifest), encoding="utf-8", newline="\n")
    logger.info("wrote HTML report %s", path)
    return path


def render_comparison(comparison: dict[str, Any], links: dict[str, str] | None = None) -> str:
    """Render a comparison with escaped values and relative scan links."""
    template = _environment().get_template("comparison.html.j2")
    return template.render(comparison=comparison, links=links or {}) + "\n"


def write_comparison(
    path: Path, comparison: dict[str, Any], links: dict[str, str] | None = None
) -> Path:
    """Write a standalone HTML comparison report."""
    path.write_text(render_comparison(comparison, links), encoding="utf-8", newline="\n")
    logger.info("wrote HTML comparison %s", path)
    return path
