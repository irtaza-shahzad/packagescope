"""Record npm audit JSON in a disposable lockfile-only probe project."""

from __future__ import annotations

import json
import logging
import shutil
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from packagescope.catalog import Target
from packagescope.prep.vendor import PrepError

logger = logging.getLogger(__name__)


def _run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    executable = shutil.which("npm")
    if executable is None:
        raise PrepError("npm is not on PATH")
    try:
        return subprocess.run(
            [executable, *args[1:]],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PrepError(f"npm command failed: {args[1]}: {exc}") from exc


def npm_version(repo_root: Path) -> str:
    """Read the installed npm package metadata without launching another host command."""
    executable = shutil.which("npm")
    if executable is None:
        raise PrepError("npm is not on PATH")
    path = Path(executable).resolve()
    candidates = (
        path.parent / "node_modules" / "npm" / "package.json",
        path.parent.parent / "package.json",
        path.parent.parent.parent / "package.json",
    )
    for candidate in candidates:
        try:
            data = json.loads(candidate.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if data.get("name") == "npm" and isinstance(data.get("version"), str):
            return data["version"]
    raise PrepError("cannot determine npm version from its installed package.json")


def record_target(repo_root: Path, target: Target, version: str, *, refresh: bool = False) -> bool:
    """Write raw audit output and metadata; return False when an existing record is retained."""
    if not target.registry or not target.advisory:
        raise PrepError(f"no advisory destination for {target.spec}")
    raw_path = repo_root / target.advisory
    meta_path = raw_path.with_suffix(".meta.json")
    if not refresh and raw_path.is_file() and meta_path.is_file():
        return False
    with tempfile.TemporaryDirectory(prefix="packagescope-audit-") as directory:
        probe = Path(directory)
        package = {
            "name": "ps-audit-probe",
            "version": "0.0.0",
            "private": True,
            "dependencies": {target.name: target.version},
        }
        (probe / "package.json").write_text(
            json.dumps(package, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        install = _run(
            [
                "npm",
                "install",
                "--package-lock-only",
                "--ignore-scripts",
                "--no-audit",
                "--no-fund",
            ],
            probe,
        )
        if install.returncode != 0 or not (probe / "package-lock.json").is_file():
            raise PrepError(
                f"lockfile preparation failed for {target.spec}: {install.stderr.strip()}"
            )
        audit = _run(["npm", "audit", "--json"], probe)
        if audit.returncode not in (0, 1):
            raise PrepError(f"npm audit failed for {target.spec}: {audit.stderr.strip()}")
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path.write_text(audit.stdout, encoding="utf-8", newline="\n")
    metadata = {
        "recorded_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "npm_version": version,
        "command": ["npm", "audit", "--json"],
        "exit_code": audit.returncode,
        "stderr": audit.stderr,
    }
    meta_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    logger.info("recorded npm audit for %s -> %s", target.spec, target.advisory)
    return True


def record_all(repo_root: Path, targets: list[Target], *, refresh: bool = False) -> list[str]:
    """Record audit reports for real targets, reusing existing snapshots by default."""
    version = npm_version(repo_root)
    recorded: list[str] = []
    for target in targets:
        if record_target(repo_root, target, version, refresh=refresh):
            recorded.append(target.spec)
    return recorded
