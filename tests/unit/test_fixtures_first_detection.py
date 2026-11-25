from __future__ import annotations

import base64
import json

from tests.support import REPO_ROOT, find_opens, inet_connects

TRACES = REPO_ROOT / "tests" / "fixtures" / "traces"
COLLECTOR = REPO_ROOT / "tests" / "fixtures" / "collector"
CREDENTIALS = "/home/sandbox/.aws/credentials"


def test_real_fixture_shows_credentials_read_only_in_payload_version() -> None:
    """T-P1-05 (offline, on the captured fixtures)"""
    assert find_opens(TRACES / "datefmt-demo-1.1.0.install.trace", CREDENTIALS)
    assert not find_opens(TRACES / "datefmt-demo-1.0.0.install.trace", CREDENTIALS)


def test_real_benign_fixture_has_no_inet_connects() -> None:
    assert inet_connects(TRACES / "datefmt-demo-1.0.0.install.trace") == []
    targets = " ".join(inet_connects(TRACES / "datefmt-demo-1.1.0.install.trace"))
    assert "203.0.113.10" in targets
    assert "htons(8080)" in targets


def test_collector_fixture_contains_the_run_canary() -> None:
    manifest = json.loads((TRACES / "datefmt-demo-1.1.0.manifest.json").read_text(encoding="utf-8"))
    lines = (COLLECTOR / "datefmt-demo-1.1.0.collector.jsonl").read_text(encoding="utf-8")
    records = [json.loads(line) for line in lines.splitlines()]
    assert len(records) == 1
    body = base64.b64decode(records[0]["body_b64"]).decode("utf-8")
    assert manifest["canary"] in body
    assert records[0]["remote"] != manifest["network"]["collector_ip"]
