from __future__ import annotations

from tests.support import REPO_ROOT, find_opens, inet_connects

TRACE = REPO_ROOT / "tests" / "fixtures" / "traces" / "synthetic-first-detection.trace"


def test_find_opens_matches_open_family_only() -> None:
    """P1.7 first-detection helper"""
    hits = find_opens(TRACE, "/home/sandbox/.aws/credentials")
    assert len(hits) == 2
    assert hits[0].startswith("30 ")
    assert hits[1].startswith("32 ")


def test_inet_connects_ignores_unix_sockets() -> None:
    hits = inet_connects(TRACE)
    assert len(hits) == 1
    assert "203.0.113.10" in hits[0]
