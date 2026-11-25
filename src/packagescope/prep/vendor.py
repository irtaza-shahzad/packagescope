"""Vendor registry tarballs after checking package metadata; never run package code on host."""

from __future__ import annotations

import json
import logging
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from packagescope import catalog
from packagescope.catalog import Target

logger = logging.getLogger(__name__)
INSTALL_SCRIPTS = frozenset({"preinstall", "install", "postinstall"})


class PrepError(RuntimeError):
    """Registry preparation failed or a target did not pass the metadata check."""


@dataclass(frozen=True)
class VendoredTarball:
    spec: str
    path: str
    sha256: str


def _npm(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    executable = shutil.which("npm")
    if executable is None:
        raise PrepError("npm is not on PATH")
    try:
        return subprocess.run(
            [executable, *args[1:]],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PrepError(f"npm command failed: {args[1]}: {exc}") from exc


def check_metadata(target: Target, prep_dir: Path) -> None:
    """Reject dependencies and install hooks before downloading a registry tarball."""
    result = _npm(["npm", "view", target.spec, "dependencies", "scripts", "--json"], prep_dir)
    if result.returncode != 0:
        raise PrepError(f"npm view failed for {target.spec}: {result.stderr.strip()}")
    try:
        data = json.loads(result.stdout or "{}")
    except ValueError as exc:
        raise PrepError(f"npm view returned malformed JSON for {target.spec}") from exc
    if not isinstance(data, dict):
        raise PrepError(f"npm view returned unexpected metadata for {target.spec}")
    dependencies = data.get("dependencies") or {}
    scripts = data.get("scripts") or {}
    if not isinstance(dependencies, dict) or not isinstance(scripts, dict):
        raise PrepError(f"npm view returned unexpected metadata for {target.spec}")
    if dependencies:
        raise PrepError(
            f"{target.spec} has dependencies; only dependency-free packages are allowed"
        )
    hooks = sorted(INSTALL_SCRIPTS.intersection(scripts))
    if hooks:
        raise PrepError(f"{target.spec} has install lifecycle scripts: {', '.join(hooks)}")


def vendor_target(repo_root: Path, target: Target) -> VendoredTarball:
    """Check metadata, pack with scripts disabled, and return the tarball hash."""
    if target.kind != "real" or not target.registry:
        raise PrepError(f"cannot vendor non-registry target {target.spec}")
    destination = (repo_root / target.tarball).parent
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="packagescope-vendor-") as directory:
        prep_dir = Path(directory)
        check_metadata(target, prep_dir)
        result = _npm(
            [
                "npm",
                "pack",
                target.spec,
                "--ignore-scripts",
                "--pack-destination",
                str(destination),
            ],
            prep_dir,
        )
    if result.returncode != 0:
        raise PrepError(f"npm pack failed for {target.spec}: {result.stderr.strip()}")
    path = repo_root / target.tarball
    if not path.is_file():
        raise PrepError(f"npm pack did not create {target.tarball}")
    sha = catalog.sha256_file(path)
    logger.info("vendored %s -> %s (%s)", target.spec, target.tarball, sha[:12])
    return VendoredTarball(target.spec, target.tarball, sha)


def vendor_all(repo_root: Path, targets: list[Target]) -> list[VendoredTarball]:
    """Vendor each real target sequentially and update the catalog lock."""
    results = [vendor_target(repo_root, target) for target in targets]
    catalog.write_lock(
        repo_root, {item.spec: {"path": item.path, "sha256": item.sha256} for item in results}
    )
    return results
