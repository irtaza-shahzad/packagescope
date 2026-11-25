from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_gitattributes_forces_lf_for_shell_scripts() -> None:
    lines = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert ["*.sh", "text", "eol=lf"] in [line.split() for line in lines]


def test_no_crlf_under_sandbox() -> None:
    sandbox = REPO_ROOT / "sandbox"
    offenders = [
        str(path.relative_to(REPO_ROOT))
        for path in sandbox.rglob("*")
        if path.is_file() and b"\r\n" in path.read_bytes()
    ]
    assert offenders == [], f"CRLF line endings break the sandbox image: {offenders}"
