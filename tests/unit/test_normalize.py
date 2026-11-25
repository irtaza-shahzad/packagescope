"""Normalization and signatures (Phase 2, P2.6)."""

from __future__ import annotations

from packagescope.trace.normalize import Normalizer, endpoint_key, signature

LABELS = {"127.0.0.11:53": "dns-resolver:53"}


def test_collector_ip_and_dns_resolver_labels():
    """T-P2-09"""
    normalizer = Normalizer(LABELS, collector_ip="172.22.0.2")
    assert normalizer.endpoint("AF_INET", "172.22.0.2", 8080) == "collector:8080"
    assert normalizer.endpoint("AF_INET", "127.0.0.11", 53) == "dns-resolver:53"
    assert normalizer.endpoint("AF_INET", "172.22.0.2", 9999) == "172.22.0.2:9999"
    assert normalizer.endpoint("AF_INET", "203.0.113.10", 80) == "203.0.113.10:80"


def test_unknown_collector_ip_leaves_raw_endpoint():
    """T-P2-09"""
    normalizer = Normalizer(LABELS, collector_ip=None)
    assert normalizer.endpoint("AF_INET", "172.22.0.2", 8080) == "172.22.0.2:8080"


def test_ipv6_formatting():
    """T-P2-09"""
    assert endpoint_key("AF_INET6", "::1", 80) == "[::1]:80"
    assert endpoint_key("AF_INET6", "2001:0db8:0000::0001", 443) == "[2001:db8::1]:443"
    assert endpoint_key("AF_INET6", "::ffff:172.22.0.2", 8080) == "172.22.0.2:8080"
    assert endpoint_key("AF_INET6", "not-an-ip", 1) == "[not-an-ip]:1"
    assert endpoint_key("AF_INET", None, None) == "?:?"
    normalizer = Normalizer(LABELS, collector_ip="172.22.0.2")
    assert normalizer.endpoint("AF_INET6", "::ffff:172.22.0.2", 8080) == "collector:8080"


def test_path_normalization_and_run_specific_markers():
    """T-P2-09"""
    run_id = "20261126T101500Z-datefmt-demo-1.1.0-a3f9"
    normalizer = Normalizer(run_markers=[run_id, ""])
    assert normalizer.path("//etc//passwd") == "/etc/passwd"
    assert normalizer.path("/a/./b/../c") == "/a/c"
    assert normalizer.path(f"/tmp/{run_id}/x") == "/tmp/<run>/x"
    assert normalizer.path("") == ""
    assert normalizer.resolve("x/y", "/base") == ("/base/x/y", True)
    assert normalizer.resolve("x/y", None) == ("x/y", True)
    assert normalizer.resolve("/abs", "/base") == ("/abs", False)


def test_signatures_are_stable_across_runs():
    """T-P2-09"""
    first = Normalizer(LABELS, collector_ip="172.22.0.2", run_markers=["RUN-A"])
    second = Normalizer(LABELS, collector_ip="172.19.0.5", run_markers=["RUN-B"])
    assert signature("network", "connect", first.endpoint("AF_INET", "172.22.0.2", 8080)) == (
        signature("network", "connect", second.endpoint("AF_INET", "172.19.0.5", 8080))
    )
    assert first.path("/tmp/RUN-A/f") == second.path("/tmp/RUN-B/f")
    assert signature("file", "read", "/etc/passwd") == "file:read:/etc/passwd"
