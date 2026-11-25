"""Collector log analysis: what reached the collector, when, and whether it held the canary."""

from __future__ import annotations

import base64
import binascii
import json
import logging
import re
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)

COLLECTOR_LOG = Path("raw") / "collector" / "collector.jsonl"
PHASES = ("install", "use")
MAX_EVIDENCE_CHARS = 1000

_JSON_UNICODE_RE = re.compile(r"\\u([0-9a-fA-F]{4})")
_JSON_SIMPLE = {'\\"': '"', "\\\\": "\\", "\\/": "/", "\\n": "\n", "\\r": "\r", "\\t": "\t"}


@dataclass
class CollectorRequest:
    line: int
    ts: float
    method: str
    path: str
    body_len: int
    truncated: bool
    canary_delivered: bool
    phase: str
    raw: str

    def delivery_dict(self) -> dict[str, object]:
        return {
            "bytes": self.body_len,
            "canary_delivered": self.canary_delivered,
            "method": self.method,
            "path": self.path,
            "phase": self.phase,
            "ts": self.ts,
        }


@dataclass
class DeliveryResult:
    available: bool
    requests: list[CollectorRequest] = field(default_factory=list)
    malformed: int = 0

    def in_phase(self, phase: str) -> list[CollectorRequest]:
        return [r for r in self.requests if r.phase == phase]


def _json_unescape(text: str) -> str:
    text = _JSON_UNICODE_RE.sub(lambda m: chr(int(m.group(1), 16)), text)
    for escaped, plain in _JSON_SIMPLE.items():
        text = text.replace(escaped, plain)
    return text


def contains_canary(body: bytes, canary: str) -> bool:
    """Raw, URL-encoded and JSON-escaped forms of the body are all searched."""
    if not canary:
        return False
    text = body.decode("utf-8", errors="replace")
    forms = (text, urllib.parse.unquote_plus(text), _json_unescape(text))
    return any(canary in form for form in forms)


def phase_for(ts: float, marks: dict[str, float]) -> str:
    """install_start <= ts <= install_end -> install; same for use; otherwise unknown."""
    for phase in PHASES:
        start = marks.get(f"{phase}_start")
        end = marks.get(f"{phase}_end")
        if start is not None and end is not None and start <= ts <= end:
            return phase
    return "unknown"


def analyze_delivery(
    run_dir: Path, canary: str, marks: dict[str, float], collector_ready: bool = True
) -> DeliveryResult:
    path = run_dir / COLLECTOR_LOG
    if not collector_ready or not path.is_file():
        return DeliveryResult(available=False)
    result = DeliveryResult(available=True)
    text = path.read_text(encoding="utf-8", errors="replace")
    for line_no, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            body = base64.b64decode(record.get("body_b64", ""), validate=True)
            ts = float(record["ts"])
        except (ValueError, KeyError, TypeError, binascii.Error):
            result.malformed += 1
            logger.warning("malformed collector record at line %d", line_no)
            continue
        result.requests.append(
            CollectorRequest(
                line=line_no,
                ts=ts,
                method=str(record.get("method", "")),
                path=str(record.get("path", "")),
                body_len=int(record.get("body_len", len(body))),
                truncated=bool(record.get("truncated", False)),
                canary_delivered=contains_canary(body, canary),
                phase=phase_for(ts, marks),
                raw=line[:MAX_EVIDENCE_CHARS],
            )
        )
    return result
