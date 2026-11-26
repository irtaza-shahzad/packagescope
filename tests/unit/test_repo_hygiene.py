from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_gitattributes_forces_lf_for_shell_scripts() -> None:
    lines = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert ["*.sh", "text", "eol=lf"] in [line.split() for line in lines]


def test_harness_has_no_carriage_returns() -> None:
    """T-P1-12"""
    assert b"\r" not in (REPO_ROOT / "sandbox" / "image" / "harness.sh").read_bytes()


def test_fallback_html_is_checked_out_with_lf() -> None:
    lines = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert ["*.html", "text", "eol=lf"] in [line.split() for line in lines]
    html_files = list((REPO_ROOT / "docs" / "demo" / "fallback").rglob("*.html"))
    assert html_files
    assert all(b"\r\n" not in path.read_bytes() for path in html_files)


def test_no_crlf_under_sandbox() -> None:
    sandbox = REPO_ROOT / "sandbox"
    offenders = [
        str(path.relative_to(REPO_ROOT))
        for path in sandbox.rglob("*")
        if path.is_file() and b"\r\n" in path.read_bytes()
    ]
    assert offenders == [], f"CRLF line endings break the sandbox image: {offenders}"
