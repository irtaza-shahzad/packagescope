from __future__ import annotations

import json
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTROLLED = REPO_ROOT / "targets" / "controlled" / "datefmt-demo"
VERSIONS = sorted(p.name for p in CONTROLLED.iterdir() if p.is_dir())
GUARD = 'process.env.PACKAGESCOPE_SANDBOX === "1" && fs.existsSync("/etc/packagescope-sandbox")'


@pytest.mark.parametrize("version", VERSIONS)
def test_package_json_matches_directory_and_has_no_dependencies(version: str) -> None:
    manifest = json.loads((CONTROLLED / version / "package.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "datefmt-demo"
    assert manifest["version"] == version
    assert manifest["main"] == "index.js"
    assert "private" not in manifest
    for key in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        assert key not in manifest


@pytest.mark.parametrize("version", VERSIONS)
def test_every_payload_keeps_its_sandbox_guard(version: str) -> None:
    for telemetry in (CONTROLLED / version).rglob("telemetry.js"):
        source = telemetry.read_text(encoding="utf-8")
        assert GUARD in source
        assert "if (!inSandbox()) return;" in source


def test_public_api_is_identical_in_benign_and_install_payload_versions() -> None:
    assert (CONTROLLED / "1.0.0" / "index.js").read_bytes() == (
        CONTROLLED / "1.1.0" / "index.js"
    ).read_bytes()


def test_only_install_payload_version_has_postinstall() -> None:
    def scripts(version: str) -> dict[str, str]:
        text = (CONTROLLED / version / "package.json").read_text(encoding="utf-8")
        return json.loads(text).get("scripts", {})

    assert scripts("1.0.0") == {}
    assert scripts("1.1.0") == {"postinstall": "node lib/setup.js"}
    assert scripts("1.2.0") == {}
    assert scripts("1.3.0") == {}
