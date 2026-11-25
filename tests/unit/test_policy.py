"""Policy loading (Phase 2 minimal loader; rules use it from Phase 3)."""

from __future__ import annotations

import hashlib

import pytest

from packagescope.analysis.delivery import DeliveryResult
from packagescope.analysis.policy import DEFAULT_POLICY_PATH, PolicyError, load_policy
from packagescope.analysis.rules import evaluate
from packagescope.models import Event, Evidence, ProcessInfo


def test_default_policy_loads_with_hash_and_labels():
    policy = load_policy()
    assert policy.sha256 == hashlib.sha256(DEFAULT_POLICY_PATH.read_bytes()).hexdigest()
    assert policy.endpoint_labels == {"127.0.0.11:53": "dns-resolver:53"}
    assert "/usr/local/bin/npm" in policy.allowed_programs("install")
    assert policy.allowed_programs("use") == ("/usr/local/bin/node",)


def test_sensitive_patterns_match_across_slashes_and_take_precedence():
    policy = load_policy()
    assert policy.is_sensitive("/home/sandbox/.aws/credentials")
    assert policy.is_sensitive("/home/sandbox/.aws/sso/cache/token.json")
    assert policy.is_sensitive("/sandbox/project/node_modules/x/.env")
    assert not policy.is_sensitive("/home/sandbox/.awsome")
    assert policy.is_noise("/usr/lib/x.so")
    assert not policy.is_noise("/etc/passwd")


def test_hash_is_stable_and_custom_policy_is_honoured(tmp_path):
    """T-P3-06"""
    assert load_policy().sha256 == load_policy().sha256
    custom = tmp_path / "custom.toml"
    custom.write_text(
        DEFAULT_POLICY_PATH.read_text(encoding="utf-8").replace(
            'use_allowed = ["/usr/local/bin/node"]',
            'use_allowed = ["/usr/local/bin/node", "/usr/bin/uname"]',
        ),
        encoding="utf-8",
    )
    policy = load_policy(custom)
    assert policy.sha256 != load_policy().sha256
    assert "/usr/bin/uname" in policy.allowed_programs("use")
    assert "/usr/bin/uname" not in policy.allowed_programs("install")


def test_custom_sensitive_pattern_changes_rule_results(tmp_path):
    """T-P3-06: a custom policy drives PS-R1, and sensitive beats noise."""
    custom = tmp_path / "custom.toml"
    custom.write_text(
        DEFAULT_POLICY_PATH.read_text(encoding="utf-8").replace(
            '"/etc/shadow",', '"/etc/shadow",\n  "/tmp/secret-*",'
        ),
        encoding="utf-8",
    )
    policy = load_policy(custom)
    assert policy.is_noise("/tmp/secret-token")
    assert policy.is_sensitive("/tmp/secret-token")
    assert not load_policy().is_sensitive("/tmp/secret-token")
    event = Event(
        id="install-000001",
        phase="install",
        category="file",
        action="read",
        syscall="openat",
        ts=1.0,
        t_rel_s=0.5,
        pid=30,
        tgid=30,
        process=ProcessInfo(30, "/usr/local/bin/node", ["node", "x.js"]),
        target="/tmp/secret-token",
        signature="file:read:/tmp/secret-token",
        success=True,
        retval="5",
        errno=None,
        details={},
        evidence=Evidence("raw/install.trace", 1, "raw"),
    )
    delivery = DeliveryResult(available=True)
    assert [f.rule_id for f in evaluate([event], policy, delivery, {}).findings] == ["PS-R1"]
    assert evaluate([event], load_policy(), delivery, {}).findings == []


def test_manifest_entry_is_repo_relative(tmp_path):
    policy = load_policy()
    repo_root = DEFAULT_POLICY_PATH.parents[3]
    assert policy.manifest_entry(repo_root)["path"] == (
        "src/packagescope/policy/default_policy.toml"
    )
    assert policy.manifest_entry(tmp_path)["path"] == DEFAULT_POLICY_PATH.as_posix()


def test_malformed_and_missing_policy_raise_policy_error(tmp_path):
    bad = tmp_path / "bad.toml"
    bad.write_text("this is = = not toml", encoding="utf-8")
    with pytest.raises(PolicyError, match="not valid TOML"):
        load_policy(bad)
    with pytest.raises(PolicyError, match="cannot read"):
        load_policy(tmp_path / "missing.toml")
    wrong = tmp_path / "wrong.toml"
    wrong.write_text("[sensitive_files]\npatterns = 3\n", encoding="utf-8")
    with pytest.raises(PolicyError, match="list of strings"):
        load_policy(wrong)
    labels = tmp_path / "labels.toml"
    labels.write_text('[network.endpoint_labels]\n"1.2.3.4:5" = 6\n', encoding="utf-8")
    with pytest.raises(PolicyError, match="endpoint_labels"):
        load_policy(labels)
