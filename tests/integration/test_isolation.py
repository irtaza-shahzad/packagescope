from __future__ import annotations

import json
from pathlib import Path

import pytest

from packagescope import config
from tests.support import REPO_ROOT, collector_records, sandbox_session

pytestmark = pytest.mark.docker

PROBES = REPO_ROOT / "tests" / "fixtures" / "probes"


def test_egress_to_internet_is_blocked(tmp_path: Path) -> None:
    """T-P1-02"""
    with sandbox_session(tmp_path, collector=False) as session:
        session.write_input("probe.js", (PROBES / "egress.js").read_bytes())
        result = session.sh("node /input/probe.js")
    assert result.returncode == 0, result.stderr
    outcome = json.loads(result.stdout.strip().splitlines()[-1])
    for name in ("tcp", "http"):
        assert outcome[name]["ok"] is False, outcome
        assert outcome[name]["ms"] < 5000, outcome


def test_collector_reachable_and_records_request(tmp_path: Path) -> None:
    """T-P1-03"""
    with sandbox_session(tmp_path) as session:
        session.write_input("probe.js", (PROBES / "collector.js").read_bytes())
        result = session.sh("node /input/probe.js")
        session.client.stop(f"{config.CONTAINER_PREFIX}col-{session.run_id}")
        records = collector_records(session.run_dir)
    assert "STATUS 200" in result.stdout, result.stdout + result.stderr
    assert len(records) == 1
    record = records[0]
    assert record["method"] == "POST"
    assert record["path"] == "/probe"
    assert json.loads(record["body"]) == {"probe": "packagescope-isolation-test"}
    assert record["truncated"] is False


def test_running_sandbox_is_hardened(tmp_path: Path) -> None:
    """T-P1-08"""
    with sandbox_session(tmp_path, collector=False) as session:
        name = session.start_detached()
        info = session.client.inspect(name)
        uid = session.client.run(["exec", name, "id", "-u"], timeout=30).stdout.strip()
    assert info is not None
    host = info["HostConfig"]
    assert host["CapDrop"] == ["ALL"]
    assert not host.get("CapAdd")
    assert "no-new-privileges" in host["SecurityOpt"]
    assert host["Memory"] == 512 * 1024 * 1024
    assert host["MemorySwap"] == 512 * 1024 * 1024
    assert host["PidsLimit"] == 256
    assert host["Privileged"] is False
    assert host["Init"] is True
    assert list(info["NetworkSettings"]["Networks"]) == [config.SANDBOX_NETWORK]
    mounts = {m["Destination"]: m for m in info["Mounts"]}
    assert set(mounts) == {"/input", "/out"}
    assert mounts["/input"]["RW"] is False
    assert mounts["/out"]["RW"] is True
    assert uid == "1001"
