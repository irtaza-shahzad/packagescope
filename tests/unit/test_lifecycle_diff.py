"""Lifecycle scripts read from the tarball on the host, never executed (FR-CMP-07)."""

from __future__ import annotations

import io
import json
import tarfile
from pathlib import Path

from packagescope.analysis.compare import lifecycle_scripts
from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled


def make_tarball(path: Path, files: dict[str, bytes]) -> Path:
    with tarfile.open(path, "w:gz") as archive:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return path


def test_postinstall_is_added_from_1_0_0_to_1_1_0(tmp_repo: Path):
    """T-P4-11"""
    build_controlled(tmp_repo, load_catalog(tmp_repo))
    dist = tmp_repo / "targets" / "dist"
    assert lifecycle_scripts(dist / "datefmt-demo-1.0.0.tgz") == []
    assert lifecycle_scripts(dist / "datefmt-demo-1.1.0.tgz") == ["postinstall"]
    assert lifecycle_scripts(dist / "datefmt-demo-1.2.0.tgz") == []


def test_only_lifecycle_names_and_bad_archives(tmp_path: Path):
    """T-P4-11"""
    scripts = {"scripts": {"test": "x", "prepare": "y", "preinstall": "z", "build": "w"}}
    good = make_tarball(
        tmp_path / "good.tgz", {"package/package.json": json.dumps(scripts).encode()}
    )
    assert lifecycle_scripts(good) == ["preinstall", "prepare"]
    none = make_tarball(tmp_path / "none.tgz", {"package/package.json": b'{"name": "x"}'})
    assert lifecycle_scripts(none) == []
    missing = make_tarball(tmp_path / "missing.tgz", {"package/index.js": b"1"})
    assert lifecycle_scripts(missing) is None
    garbled = make_tarball(tmp_path / "garbled.tgz", {"package/package.json": b"{not json"})
    assert lifecycle_scripts(garbled) is None
    assert lifecycle_scripts(tmp_path / "absent.tgz") is None
