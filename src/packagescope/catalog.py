"""Catalog and lock loading, package spec validation and hash checks (DATA-CONTRACTS section 1)."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from packagescope import config

SPEC_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*@\d+\.\d+\.\d+$")
SCHEMA_VERSION = "1.0"


class CatalogError(Exception):
    """Invalid package spec or unknown package/version (CLI exit 2)."""


class IntegrityError(Exception):
    """Missing prep artefact or hash mismatch (CLI exit 4)."""


@dataclass(frozen=True)
class Target:
    name: str
    version: str
    kind: str
    registry: bool
    tarball: str
    source: str | None = None
    usage_script: str | None = None
    scenario: str | None = None
    notes: str = ""
    advisory: str | None = None

    @property
    def spec(self) -> str:
        return f"{self.name}@{self.version}"


def invalid_spec_message(spec: str) -> str:
    return (
        f"invalid package spec '{spec}': expected name@MAJOR.MINOR.PATCH from the catalog "
        "(see 'packagescope list')"
    )


def parse_spec(spec: str) -> tuple[str, str]:
    if not SPEC_RE.match(spec):
        raise CatalogError(invalid_spec_message(spec))
    name, version = spec.rsplit("@", 1)
    return name, version


@dataclass(frozen=True)
class Catalog:
    targets: tuple[Target, ...]

    def resolve(self, spec: str) -> Target:
        name, version = parse_spec(spec)
        for target in self.targets:
            if target.name == name and target.version == version:
                return target
        raise CatalogError(invalid_spec_message(spec))

    def controlled(self) -> list[Target]:
        return [t for t in self.targets if t.kind == "controlled" and t.source]


def load_catalog(repo_root: Path) -> Catalog:
    data = json.loads((repo_root / config.CATALOG_FILE).read_text(encoding="utf-8"))
    targets: list[Target] = []
    for package in data["packages"]:
        for version, entry in sorted(package["versions"].items()):
            targets.append(
                Target(
                    name=package["name"],
                    version=version,
                    kind=package["kind"],
                    registry=bool(package.get("registry", False)),
                    tarball=entry["tarball"],
                    source=entry.get("source"),
                    usage_script=entry.get("usage_script", package.get("usage_script")),
                    scenario=entry.get("scenario"),
                    notes=entry.get("notes", ""),
                    advisory=entry.get("advisory"),
                )
            )
    return Catalog(tuple(targets))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def load_lock(repo_root: Path) -> dict[str, Any]:
    path = repo_root / config.LOCK_FILE
    if not path.is_file():
        return {"schema_version": SCHEMA_VERSION, "tarballs": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def write_lock(repo_root: Path, tarballs: dict[str, dict[str, str]]) -> bool:
    """Merge `tarballs` into the lock file. Returns False if nothing changed (file untouched)."""
    lock = load_lock(repo_root)
    merged = {**lock.get("tarballs", {}), **tarballs}
    if merged == lock.get("tarballs"):
        return False
    document = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tarballs": dict(sorted(merged.items())),
    }
    path = repo_root / config.LOCK_FILE
    path.write_text(
        json.dumps(document, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return True


def verify_tarball(repo_root: Path, target: Target, lock: dict[str, Any] | None = None) -> str:
    """Return the tarball SHA-256 if it exists and matches the lock, else raise IntegrityError."""
    lock = load_lock(repo_root) if lock is None else lock
    path = repo_root / target.tarball
    if not path.is_file():
        hint = "packagescope prep --targets-only" if target.kind == "controlled" else "prep"
        raise IntegrityError(f"tarball missing for {target.spec}: {target.tarball} -> run '{hint}'")
    entry = lock.get("tarballs", {}).get(target.spec)
    if entry is None:
        raise IntegrityError(f"{target.spec} is not in {config.LOCK_FILE.as_posix()} -> run prep")
    actual = sha256_file(path)
    if actual != entry["sha256"]:
        raise IntegrityError(
            f"hash mismatch for {target.spec}: expected {entry['sha256'][:12]}..., got "
            f"{actual[:12]}... -> re-run prep"
        )
    return actual
