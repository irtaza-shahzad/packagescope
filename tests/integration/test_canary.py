from __future__ import annotations

import json
from pathlib import Path

import pytest

from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from tests.support import REPO_ROOT

pytestmark = pytest.mark.docker

PROBE = REPO_ROOT / "tests" / "fixtures" / "probes" / "canary.js"


def test_canary_only_in_planted_files(tmp_path: Path) -> None:
    """T-P1-09: files contain the canary; no process environment does (not even PID 1)."""
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    target = load_catalog(REPO_ROOT).resolve("datefmt-demo@1.0.0")
    result = runner.run_scan(
        REPO_ROOT,
        target,
        runner.RunOptions(phases=["use"], out_dir=tmp_path / "runs", usage_override=PROBE),
    )
    canary = result.manifest["canary"]
    assert runner.phase_exit_code(result.run_dir, "use") == 0
    stdout = (result.run_dir / "raw" / "use.stdout.log").read_text(encoding="utf-8")
    data = json.loads(stdout.strip().splitlines()[-1])
    assert canary in data["aws"]
    assert f"aws_secret_access_key = {canary}\n" in data["aws"]
    assert "\r" not in data["aws"] and "\r" not in data["ssh"]
    assert "aws_access_key_id = AKIAPACKAGESCOPEFAKE0" in data["aws"]
    assert canary in data["ssh"]
    assert canary not in data["env"]
    assert "1" in data["environs"]
    for pid, environ in data["environs"].items():
        assert canary not in environ, f"canary visible in /proc/{pid}/environ"
    assert "PSCANARY" not in json.dumps(result.manifest["docker_run_args"])
