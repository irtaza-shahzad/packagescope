"""Deterministic tarball builder for controlled packages (TARGET-PACKAGES section 1.5).

Uses only tarfile/gzip: no npm, so no package script can run on the host (SAFETY-POLICY 1.2).
"""

from __future__ import annotations

import gzip
import hashlib
import io
import logging
import tarfile
from dataclasses import dataclass
from pathlib import Path

from packagescope import catalog
from packagescope.catalog import Catalog

logger = logging.getLogger(__name__)

# Normalised to LF so the hash does not depend on the checkout's line-ending settings.
TEXT_SUFFIXES = frozenset({".js", ".cjs", ".mjs", ".json", ".md", ".txt"})
FILE_MODE = 0o644
DIR_MODE = 0o755


@dataclass(frozen=True)
class BuiltTarball:
    spec: str
    path: str
    sha256: str


def _read_member(path: Path) -> bytes:
    data = path.read_bytes()
    if path.suffix.lower() in TEXT_SUFFIXES:
        data = data.replace(b"\r\n", b"\n")
    return data


def _info(name: str, *, is_dir: bool, size: int = 0) -> tarfile.TarInfo:
    info = tarfile.TarInfo(name)
    info.mtime = 0
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    if is_dir:
        info.type = tarfile.DIRTYPE
        info.mode = DIR_MODE
    else:
        info.mode = FILE_MODE
        info.size = size
    return info


def tarball_bytes(source: Path) -> bytes:
    """Return a gzip'd tar of `source` with entries under `package/` and normalised metadata."""
    files = sorted((p.relative_to(source).as_posix(), p) for p in source.rglob("*") if p.is_file())
    if not files:
        raise ValueError(f"no files in {source}")
    dirs = {"package"}
    for rel, _ in files:
        parts = rel.split("/")[:-1]
        for i in range(1, len(parts) + 1):
            dirs.add("package/" + "/".join(parts[:i]))
    entries: list[tuple[str, Path | None]] = [(d, None) for d in dirs]
    entries += [(f"package/{rel}", path) for rel, path in files]
    entries.sort(key=lambda entry: entry[0])

    raw = io.BytesIO()
    with (
        gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as gz,
        tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar,
    ):
        for name, path in entries:
            if path is None:
                tar.addfile(_info(name, is_dir=True))
            else:
                data = _read_member(path)
                tar.addfile(_info(name, is_dir=False, size=len(data)), io.BytesIO(data))
    return raw.getvalue()


def build_tarball(source: Path, dest: Path) -> str:
    """Build `dest` from `source` and return its SHA-256."""
    data = tarball_bytes(source)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def build_controlled(repo_root: Path, cat: Catalog) -> tuple[list[BuiltTarball], bool]:
    """Build every controlled tarball in the catalog and update the lock file.

    Returns the built tarballs and whether the lock file changed."""
    built: list[BuiltTarball] = []
    for target in cat.controlled():
        if target.source is None:
            continue
        sha = build_tarball(repo_root / target.source, repo_root / target.tarball)
        logger.info("built %s -> %s (%s)", target.spec, target.tarball, sha[:12])
        built.append(BuiltTarball(target.spec, target.tarball, sha))
    changed = catalog.write_lock(
        repo_root, {b.spec: {"path": b.path, "sha256": b.sha256} for b in built}
    )
    return built, changed
