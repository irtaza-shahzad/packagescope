from __future__ import annotations

from pathlib import Path

import pytest

CONFTEST = Path(__file__).resolve().parents[1] / "conftest.py"

DOCKER_TEST = """
import pytest

@pytest.mark.docker
def test_needs_docker():
    pass

def test_plain():
    pass
"""

INI = """
[pytest]
markers =
    docker: requires Docker Desktop
"""


@pytest.fixture
def project(pytester: pytest.Pytester) -> pytest.Pytester:
    pytester.makeconftest(CONFTEST.read_text(encoding="utf-8"))
    pytester.makeini(INI)
    pytester.makepyfile(test_sample=DOCKER_TEST)
    return pytester


def test_docker_marked_test_skipped_without_flag(project: pytest.Pytester) -> None:
    result = project.runpytest("--strict-markers")
    result.assert_outcomes(passed=1, skipped=1)


def test_docker_marked_test_runs_with_flag(project: pytest.Pytester) -> None:
    result = project.runpytest("--strict-markers", "--docker")
    result.assert_outcomes(passed=2)
