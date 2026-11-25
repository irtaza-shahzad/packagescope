from __future__ import annotations

import shutil
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--docker",
        action="store_true",
        default=False,
        help="run tests marked 'docker' (requires Docker Desktop and the sandbox image)",
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if config.getoption("--docker"):
        return
    skip_docker = pytest.mark.skip(reason="needs --docker (Docker Desktop and sandbox image)")
    for item in items:
        if "docker" in item.keywords:
            item.add_marker(skip_docker)


@pytest.fixture
def tmp_repo(tmp_path: Path) -> Path:
    """A minimal copy of the repository (pyproject, catalog, controlled sources, usage scripts)."""
    root = tmp_path / "repo with spaces"
    root.mkdir()
    shutil.copy2(REPO_ROOT / "pyproject.toml", root / "pyproject.toml")
    (root / "targets").mkdir()
    shutil.copy2(REPO_ROOT / "targets" / "catalog.json", root / "targets" / "catalog.json")
    for sub in ("controlled", "usage"):
        shutil.copytree(REPO_ROOT / "targets" / sub, root / "targets" / sub)
    return root
