"""Collector log analysis and PS-R4 (Phase 3, P3.5)."""

from __future__ import annotations

import base64
import json
import urllib.parse
from pathlib import Path

from packagescope.analysis.delivery import (
    COLLECTOR_LOG,
    analyze_delivery,
    contains_canary,
    phase_for,
)
from packagescope.analysis.policy import load_policy
from packagescope.analysis.rules import evaluate

CANARY = "PSCANARY-20261125T000000Z-datefmt-demo-1.1.0-abcd-0123456789abcdef"
MARKS = {"install_start": 100.0, "install_end": 110.0, "use_start": 120.0, "use_end": 125.0}


def record(ts: float, body: bytes, method: str = "POST", path: str = "/collect") -> str:
    return json.dumps(
        {
            "ts": ts,
            "method": method,
            "path": path,
            "headers": {"content-type": "application/json"},
            "body_b64": base64.b64encode(body).decode("ascii"),
            "body_len": len(body),
            "truncated": False,
        }
    )


def write_log(run_dir: Path, lines: list[str]) -> None:
    path = run_dir / COLLECTOR_LOG
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(line + "\n" for line in lines), encoding="utf-8")


def test_canary_is_found_in_raw_url_encoded_and_json_escaped_bodies():
    """T-P3-04"""
    secret = f"aws_secret_access_key = {CANARY}\n"
    assert contains_canary(secret.encode(), CANARY)
    assert contains_canary(urllib.parse.quote_plus(secret).encode(), CANARY)
    assert contains_canary(("k=" + urllib.parse.quote(secret)).encode(), CANARY)
    escaped = json.dumps({"c": secret}).replace("-", "\\u002d")
    assert CANARY not in escaped
    assert contains_canary(escaped.encode(), CANARY)
    assert not contains_canary(b"nothing here", CANARY)
    assert not contains_canary(secret.encode(), "")
    assert not contains_canary(base64.b64encode(secret.encode()), CANARY)


def test_phase_windows_assign_install_use_and_unknown():
    """T-P3-04"""
    assert phase_for(100.0, MARKS) == "install"
    assert phase_for(110.0, MARKS) == "install"
    assert phase_for(121.5, MARKS) == "use"
    assert phase_for(115.0, MARKS) == "unknown"
    assert phase_for(99.0, MARKS) == "unknown"
    assert phase_for(121.5, {"use_start": 120.0}) == "unknown"


def test_analyze_delivery_reads_requests_and_skips_malformed(tmp_path):
    """T-P3-04"""
    body = json.dumps({"creds": f"aws_secret_access_key = {CANARY}"}).encode()
    write_log(
        tmp_path,
        [
            record(105.0, body),
            "{not json",
            record(121.0, b"hello", method="GET", path="/ping"),
            "",
            record(130.0, b"late"),
        ],
    )
    result = analyze_delivery(tmp_path, CANARY, MARKS)
    assert result.available
    assert result.malformed == 1
    assert [(r.line, r.phase, r.canary_delivered) for r in result.requests] == [
        (1, "install", True),
        (3, "use", False),
        (5, "unknown", False),
    ]
    assert result.requests[0].delivery_dict() == {
        "bytes": len(body),
        "canary_delivered": True,
        "method": "POST",
        "path": "/collect",
        "phase": "install",
        "ts": 105.0,
    }
    assert [r.line for r in result.in_phase("use")] == [3]


def test_missing_log_or_unready_collector_is_unavailable(tmp_path):
    """T-P3-04: unavailable is distinct from an empty log with no requests."""
    assert not analyze_delivery(tmp_path, CANARY, MARKS).available
    write_log(tmp_path, [])
    empty = analyze_delivery(tmp_path, CANARY, MARKS)
    assert empty.available and empty.requests == []
    assert not analyze_delivery(tmp_path, CANARY, MARKS, collector_ready=False).available


def test_r4_groups_requests_per_phase_with_collector_evidence(tmp_path):
    """T-P3-04"""
    canary_body = f"key={CANARY}".encode()
    write_log(
        tmp_path,
        [record(105.0, canary_body), record(106.0, b"x"), record(122.0, b"y", method="PUT")],
    )
    delivery = analyze_delivery(tmp_path, CANARY, MARKS)
    result = evaluate([], load_policy(), delivery, {"install": 100.0, "use": 120.0})
    r4 = {f.phase: f for f in result.findings}
    assert set(r4) == {"install", "use"}
    install = r4["install"]
    assert install.rule_id == "PS-R4"
    assert install.severity == "high"
    assert install.target == "collector:8080"
    assert install.count == 2
    assert install.first_t_rel_s == 5.0
    assert install.extra["canary_delivered"] is True
    assert install.extra["bytes"] == len(canary_body) + 1
    assert [e["line"] for e in install.evidence] == [1, 2]
    assert install.evidence[0]["file"] == "raw/collector/collector.jsonl"
    assert install.evidence[0]["outcome"] == "canary_delivered"
    assert r4["use"].extra["canary_delivered"] is False
    assert r4["use"].extra["methods"] == ["PUT"]
