from __future__ import annotations

import pytest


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
