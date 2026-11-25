from __future__ import annotations

import ast
import subprocess
from pathlib import Path
from typing import Any

import pytest

from packagescope import catalog
from packagescope.prep import build_targets

PREP_DIR = Path(build_targets.__file__).resolve().parent


def test_builder_never_spawns_processes(tmp_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """T-P1-11"""

    def forbidden(*args: Any, **kwargs: Any) -> None:
        raise AssertionError(f"prep builder spawned a process: {args!r}")

    for name in ("run", "Popen", "call", "check_call", "check_output"):
        monkeypatch.setattr(subprocess, name, forbidden)
    build_targets.build_controlled(tmp_repo, catalog.load_catalog(tmp_repo))


def test_builder_does_not_import_subprocess_or_mention_npm() -> None:
    """T-P1-11"""
    source = Path(build_targets.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import | ast.ImportFrom)
        for alias in node.names
    } | {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert "subprocess" not in imported
    assert "os" not in imported
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)]
    assert not any(isinstance(s, str) and s.split()[:1] == ["npm"] for s in strings)


def _npm_command_lists() -> list[tuple[str, list[str]]]:
    """Every literal list starting with "npm" in prep code (command builders)."""
    found: list[tuple[str, list[str]]] = []
    for path in sorted(PREP_DIR.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.List) and node.elts:
                first = node.elts[0]
                if isinstance(first, ast.Constant) and first.value == "npm":
                    items = [e.value for e in node.elts if isinstance(e, ast.Constant)]
                    found.append((path.name, [str(i) for i in items]))
    return found


@pytest.mark.parametrize(
    ("module", "command"), _npm_command_lists() or [pytest.param("-", [], id="none-yet")]
)
def test_npm_commands_in_prep_ignore_scripts(module: str, command: list[str]) -> None:
    """T-P1-11"""
    if not command:
        pytest.skip("no npm command builders exist yet (Phase 5 adds vendor/advisories)")
    if command[1:2] in (["pack"], ["install"]):
        assert "--ignore-scripts" in command, f"{module}: {command}"
