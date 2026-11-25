"""Scans refuse to share the sandbox network: a second `collector` alias breaks delivery."""

from __future__ import annotations

from pathlib import Path

import pytest

from packagescope import config
from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import runner
from packagescope.sandbox.docker import DockerClient, DockerError
from tests.fake_docker import FakeDocker

OTHER = f"{config.CONTAINER_PREFIX}col-20261125T182000Z-datefmt-demo-1.1.0-beef"


def _target(tmp_repo: Path):
    build_controlled(tmp_repo, load_catalog(tmp_repo))
    return load_catalog(tmp_repo).resolve("datefmt-demo@1.1.0")


def test_scan_refuses_when_network_already_in_use(tmp_repo: Path, tmp_path: Path):
    """T-P4-12"""
    fake = FakeDocker("1.1.0", foreign=OTHER)
    with pytest.raises(DockerError, match="in use by " + OTHER):
        runner.run_scan(
            tmp_repo, _target(tmp_repo), runner.RunOptions(out_dir=tmp_path / "out"), fake
        )
    assert fake.calls == []
    assert not (tmp_path / "out").exists()


def test_scan_aborts_when_another_collector_joins_and_cleans_up(tmp_repo: Path, tmp_path: Path):
    """T-P4-12"""
    fake = FakeDocker("1.1.0", foreign=OTHER, foreign_after_collector=True)
    with pytest.raises(DockerError, match="scans cannot run concurrently"):
        runner.run_scan(
            tmp_repo, _target(tmp_repo), runner.RunOptions(out_dir=tmp_path / "out"), fake
        )
    assert "sandbox" not in fake.calls
    own = [name for name in fake.removed if name.startswith(f"{config.CONTAINER_PREFIX}col-")]
    assert len(own) == 1
    assert fake.attached == [OTHER]


def test_own_collector_alone_on_network_is_accepted(tmp_repo: Path, tmp_path: Path):
    """T-P4-12"""
    fake = FakeDocker("1.1.0")
    result = runner.run_scan(
        tmp_repo, _target(tmp_repo), runner.RunOptions(out_dir=tmp_path / "out"), fake
    )
    assert "sandbox" in fake.calls
    assert result.report is not None
    assert fake.attached == []


def test_network_containers_reads_inspect_output():
    """T-P4-12"""

    class Inspecting(DockerClient):
        def network_inspect(self, name: str) -> dict:
            return {
                "Internal": True,
                "Containers": {
                    "b1": {"Name": "packagescope-sbx-x", "IPv4Address": "172.22.0.3/16"},
                    "a0": {"Name": "packagescope-col-x", "IPv4Address": "172.22.0.2/16"},
                },
            }

    assert Inspecting().network_containers("packagescope-net") == [
        "packagescope-col-x",
        "packagescope-sbx-x",
    ]
