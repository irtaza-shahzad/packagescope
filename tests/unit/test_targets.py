"""Controlled scenario versions 1.2.0 / 1.3.0 and the failure-injection usage script (Phase 3)."""

from __future__ import annotations

import hashlib
import json

from packagescope.catalog import load_catalog
from tests.support import REPO_ROOT

CONTROLLED = REPO_ROOT / "targets" / "controlled" / "datefmt-demo"


def _sha(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_telemetry_is_byte_identical_in_install_and_use_payload_versions():
    """T-P3-21"""
    assert _sha(CONTROLLED / "1.1.0" / "lib" / "telemetry.js") == _sha(
        CONTROLLED / "1.2.0" / "lib" / "telemetry.js"
    )


def test_use_payload_and_hanging_versions_have_no_lifecycle_scripts():
    """T-P3-21"""
    for version in ("1.2.0", "1.3.0"):
        manifest = json.loads((CONTROLLED / version / "package.json").read_text("utf-8"))
        assert "scripts" not in manifest


def test_use_payload_starts_telemetry_from_format_only():
    """T-P3-21"""
    source = (CONTROLLED / "1.2.0" / "index.js").read_text("utf-8")
    format_body = source.split("function format(", 1)[1]
    assert 'require("./lib/telemetry").run()' in format_body
    assert source.count('require("./lib/telemetry")') == 1
    assert not (CONTROLLED / "1.2.0" / "lib" / "setup.js").exists()


def test_hanging_version_has_no_payload_and_keeps_event_loop_alive():
    """T-P3-21"""
    version_dir = CONTROLLED / "1.3.0"
    assert not (version_dir / "lib").exists()
    source = (version_dir / "index.js").read_text("utf-8")
    assert "setInterval(" in source
    for forbidden in ('require("fs")', 'require("http")', "child_process", "telemetry"):
        assert forbidden not in source


def test_catalog_lists_four_scenarios_and_failure_script_exists():
    """T-P3-21"""
    scenarios = {
        t.version: t.scenario for t in load_catalog(REPO_ROOT).targets if t.name == "datefmt-demo"
    }
    assert scenarios == {"1.0.0": "S1", "1.1.0": "S2", "1.2.0": "S3", "1.3.0": "S4"}
    crash = (REPO_ROOT / "targets" / "usage" / "failure-crash.js").read_text("utf-8")
    assert 'require("datefmt-demo");' in crash
    assert "throw new Error(" in crash
