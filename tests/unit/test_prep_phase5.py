"""Host-side npm command boundaries for real-package preparation."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from packagescope.catalog import load_catalog
from packagescope.prep import advisories, vendor


def test_vendor_checks_metadata_and_disables_scripts(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """T-P5-08"""
    target = load_catalog(tmp_repo).resolve("lodash@4.17.20")
    calls: list[tuple[list[str], Path]] = []
    monkeypatch.setattr(vendor.shutil, "which", lambda _: "npm.cmd")

    def run(args: list[str], *, cwd: Path, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        assert cwd.is_dir()
        calls.append((args, cwd))
        if args[1] == "view":
            return subprocess.CompletedProcess(args, 0, json.dumps({"scripts": {"test": "x"}}), "")
        path = tmp_repo / target.tarball
        path.write_bytes(b"mock package archive")
        return subprocess.CompletedProcess(args, 0, path.name, "")

    monkeypatch.setattr(vendor.subprocess, "run", run)
    result = vendor.vendor_target(tmp_repo, target)
    assert result.spec == target.spec
    assert [args[1] for args, _ in calls] == ["view", "pack"]
    assert calls[0][0][2:] == [target.spec, "dependencies", "scripts", "--json"]
    assert "--ignore-scripts" in calls[1][0]
    assert len({cwd for _, cwd in calls}) == 1
    assert all(cwd != tmp_repo and cwd.name.startswith("packagescope-vendor-") for _, cwd in calls)


@pytest.mark.parametrize(
    "metadata", [{"dependencies": {"leftpad": "1"}}, {"scripts": {"postinstall": "node x.js"}}]
)
def test_vendor_rejects_dependencies_or_install_hooks(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, metadata: dict
) -> None:
    """T-P5-08"""
    target = load_catalog(tmp_repo).resolve("lodash@4.17.20")
    monkeypatch.setattr(vendor.shutil, "which", lambda _: "npm.cmd")
    commands: list[list[str]] = []

    def run(args: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        commands.append(args)
        return subprocess.CompletedProcess(args, 0, json.dumps(metadata), "")

    monkeypatch.setattr(vendor.subprocess, "run", run)
    with pytest.raises(vendor.PrepError):
        vendor.vendor_target(tmp_repo, target)
    assert len(commands) == 1 and commands[0][1] == "view"


def test_audit_install_is_lockfile_only_inside_temp_dir(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """T-P5-08"""
    target = load_catalog(tmp_repo).resolve("lodash@4.17.20")
    monkeypatch.setattr(advisories.shutil, "which", lambda _: "npm.cmd")
    commands: list[tuple[list[str], Path]] = []

    def run(args: list[str], *, cwd: Path, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        commands.append((args, cwd))
        assert cwd != tmp_repo
        assert cwd.name.startswith("packagescope-audit-")
        package = json.loads((cwd / "package.json").read_text(encoding="utf-8"))
        assert package["dependencies"] == {"lodash": "4.17.20"}
        if args[1] == "install":
            (cwd / "package-lock.json").write_text("{}", encoding="utf-8")
            return subprocess.CompletedProcess(args, 0, "", "")
        return subprocess.CompletedProcess(args, 1, '{"error":{"summary":"test"}}', "")

    monkeypatch.setattr(advisories.subprocess, "run", run)
    assert advisories.record_target(tmp_repo, target, "10.9.2")
    assert [args[1] for args, _ in commands] == ["install", "audit"]
    assert commands[0][0][2:] == [
        "--package-lock-only",
        "--ignore-scripts",
        "--no-audit",
        "--no-fund",
    ]
    assert commands[1][0][2:] == ["--json"]
    assert (tmp_repo / target.advisory).is_file()
