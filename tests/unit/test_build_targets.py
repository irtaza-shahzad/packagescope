from __future__ import annotations

import gzip
import hashlib
import io
import json
import tarfile
from pathlib import Path

from packagescope import catalog
from packagescope.prep.build_targets import build_controlled, build_tarball, tarball_bytes


def _members(data: bytes) -> list[tarfile.TarInfo]:
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        return tar.getmembers()


def test_building_twice_gives_identical_sha256(tmp_repo: Path, tmp_path: Path) -> None:
    """T-P1-06"""
    source = tmp_repo / "targets" / "controlled" / "datefmt-demo" / "1.1.0"
    first = build_tarball(source, tmp_path / "a.tgz")
    second = build_tarball(source, tmp_path / "b.tgz")
    assert first == second
    assert hashlib.sha256((tmp_path / "a.tgz").read_bytes()).hexdigest() == first


def test_members_are_normalised_and_sorted(tmp_repo: Path) -> None:
    """T-P1-06"""
    data = tarball_bytes(tmp_repo / "targets" / "controlled" / "datefmt-demo" / "1.1.0")
    members = _members(data)
    names = [m.name for m in members]
    assert names == sorted(names)
    assert all(n == "package" or n.startswith("package/") for n in names)
    assert {"package/package.json", "package/index.js", "package/lib/telemetry.js"} <= set(names)
    for member in members:
        assert member.mtime == 0
        assert (member.uid, member.gid) == (0, 0)
        assert (member.uname, member.gname) == ("", "")
        assert member.mode == (0o755 if member.isdir() else 0o644)


def test_gzip_header_has_no_timestamp_or_name(tmp_repo: Path) -> None:
    data = tarball_bytes(tmp_repo / "targets" / "controlled" / "datefmt-demo" / "1.0.0")
    assert data[4:8] == b"\x00\x00\x00\x00"
    assert data[3] & 0x08 == 0


def test_crlf_sources_produce_the_same_tarball(tmp_path: Path) -> None:
    lf, crlf = tmp_path / "lf", tmp_path / "crlf"
    for folder, newline in ((lf, b"\n"), (crlf, b"\r\n")):
        folder.mkdir()
        (folder / "index.js").write_bytes(b'"use strict";' + newline + b"module.exports = 1;")
    assert tarball_bytes(lf) == tarball_bytes(crlf)
    with gzip.open(io.BytesIO(tarball_bytes(crlf))) as gz, tarfile.open(fileobj=gz) as tar:
        member = tar.extractfile("package/index.js")
        assert member is not None
        assert b"\r" not in member.read()


def test_build_controlled_writes_dist_and_lock(tmp_repo: Path) -> None:
    built, changed = build_controlled(tmp_repo, catalog.load_catalog(tmp_repo))
    assert changed
    assert [b.spec for b in built] == [
        "datefmt-demo@1.0.0",
        "datefmt-demo@1.1.0",
        "datefmt-demo@1.2.0",
        "datefmt-demo@1.3.0",
    ]
    lock = json.loads((tmp_repo / "targets" / "catalog.lock.json").read_text(encoding="utf-8"))
    for tarball in built:
        assert (tmp_repo / tarball.path).is_file()
        assert lock["tarballs"][tarball.spec] == {"path": tarball.path, "sha256": tarball.sha256}


def test_committed_lock_matches_sources() -> None:
    root = Path(__file__).resolve().parents[2]
    lock = catalog.load_lock(root)["tarballs"]
    for target in catalog.load_catalog(root).controlled():
        assert target.source is not None
        sha = hashlib.sha256(tarball_bytes(root / target.source)).hexdigest()
        assert lock[target.spec]["sha256"] == sha, f"re-run 'packagescope prep' ({target.spec})"


def test_rebuild_leaves_lock_untouched(tmp_repo: Path) -> None:
    cat = catalog.load_catalog(tmp_repo)
    build_controlled(tmp_repo, cat)
    lock_file = tmp_repo / "targets" / "catalog.lock.json"
    before = lock_file.read_bytes()
    _, changed = build_controlled(tmp_repo, cat)
    assert not changed
    assert lock_file.read_bytes() == before
