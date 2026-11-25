from __future__ import annotations

from pathlib import Path

import pytest

from packagescope import catalog, cli, config
from packagescope.catalog import CatalogError, IntegrityError
from packagescope.prep.build_targets import build_controlled


@pytest.mark.parametrize(
    "spec",
    ["datefmt-demo", "datefmt-demo@1.0", "Datefmt@1.0.0", "../x@1.0.0", "x@1.0.0; rm", "@1.0.0"],
)
def test_invalid_specs_are_rejected(spec: str) -> None:
    with pytest.raises(CatalogError, match="expected name@MAJOR.MINOR.PATCH"):
        catalog.parse_spec(spec)


@pytest.mark.parametrize(
    "spec", ["../x@1.0.0", "x@1.0", "X@1.0.0", "datefmt-demo@9.9.9", "a@1.0.0;rm"]
)
def test_scan_rejects_bad_specs_with_usage_exit(spec: str, tmp_repo: Path, capsys) -> None:
    """T-P3-17: rejected before any Docker call."""
    code = cli.main(["--repo-root", str(tmp_repo), "scan", spec])
    assert code == cli.EXIT_USAGE
    err = capsys.readouterr().err
    assert f"invalid package spec '{spec}'" in err
    assert "packagescope list" in err


@pytest.mark.parametrize("spec", ["datefmt-demo@1.0.0", "datefmt-demo@1.3.0"])
def test_valid_specs_resolve(spec: str, tmp_repo: Path) -> None:
    """T-P3-17"""
    assert catalog.load_catalog(tmp_repo).resolve(spec).spec == spec


def test_resolve_known_and_unknown(tmp_repo: Path) -> None:
    cat = catalog.load_catalog(tmp_repo)
    target = cat.resolve("datefmt-demo@1.1.0")
    assert target.kind == "controlled"
    assert target.tarball == "targets/dist/datefmt-demo-1.1.0.tgz"
    assert target.usage_script == "targets/usage/datefmt-demo.js"
    assert target.scenario == "S2"
    with pytest.raises(CatalogError):
        cat.resolve("datefmt-demo@9.9.9")


def test_real_catalog_paths_exist() -> None:
    root = Path(__file__).resolve().parents[2]
    for target in catalog.load_catalog(root).targets:
        if target.source:
            assert (root / target.source / "package.json").is_file()
        if target.usage_script:
            assert (root / target.usage_script).is_file()


def test_verify_tarball_missing_mismatch_and_ok(tmp_repo: Path) -> None:
    cat = catalog.load_catalog(tmp_repo)
    target = cat.resolve("datefmt-demo@1.0.0")
    with pytest.raises(IntegrityError, match="prep --targets-only"):
        catalog.verify_tarball(tmp_repo, target)
    build_controlled(tmp_repo, cat)
    assert len(catalog.verify_tarball(tmp_repo, target)) == 64
    (tmp_repo / target.tarball).write_bytes(b"tampered")
    with pytest.raises(IntegrityError, match="hash mismatch"):
        catalog.verify_tarball(tmp_repo, target)


def test_find_repo_root_walks_up(tmp_repo: Path) -> None:
    nested = tmp_repo / "targets" / "usage"
    assert config.find_repo_root(start=nested) == tmp_repo.resolve()


def test_find_repo_root_override_and_errors(tmp_repo: Path, tmp_path: Path) -> None:
    assert config.find_repo_root(override=tmp_repo) == tmp_repo.resolve()
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(config.RepoRootError):
        config.find_repo_root(override=empty)
    with pytest.raises(config.RepoRootError, match="--repo-root"):
        config.find_repo_root(start=empty)
