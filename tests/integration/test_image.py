from __future__ import annotations

from pathlib import Path

import pytest

from tests.support import sandbox_session

pytestmark = pytest.mark.docker


def test_image_tools_user_and_marker(tmp_path: Path) -> None:
    """T-P1-01"""
    with sandbox_session(tmp_path, collector=False) as session:
        result = session.sh(
            "node -v && npm -v && strace -V | head -n 1 && id -u && "
            "test -f /etc/packagescope-sandbox && echo MARKER_OK"
        )
    assert result.returncode == 0, result.stderr
    lines = result.stdout.split()
    assert lines[0].startswith("v22.")
    assert "strace" in result.stdout
    assert "1001" in lines
    assert "MARKER_OK" in lines
