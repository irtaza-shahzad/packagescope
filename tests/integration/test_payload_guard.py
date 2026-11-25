from __future__ import annotations

from pathlib import Path

import pytest

from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled
from tests.support import REPO_ROOT, collector_records, find_opens, inet_connects, sandbox_session

pytestmark = pytest.mark.docker

INSTALL_NO_SCRIPTS = (
    "cd /sandbox/project && "
    'echo \'{"name":"p","version":"0.0.0","private":true}\' > package.json && '
    "npm install --offline --no-audit --no-fund --ignore-scripts /input/package.tgz "
    "> /dev/null 2>&1 && "
)
RUN_PAYLOAD = (
    "strace -f -o /out/{name}.trace -e trace=openat,connect "
    "node -e \"require('datefmt-demo/lib/telemetry').run()\""
)


def test_payload_is_inert_without_sandbox_variable(tmp_path: Path) -> None:
    """T-P1-07"""
    build_controlled(REPO_ROOT, load_catalog(REPO_ROOT))
    tarball = (REPO_ROOT / "targets" / "dist" / "datefmt-demo-1.1.0.tgz").read_bytes()
    with sandbox_session(tmp_path) as session:
        session.write_input("package.tgz", tarball)
        guarded = session.sh(
            INSTALL_NO_SCRIPTS + "env -u PACKAGESCOPE_SANDBOX " + RUN_PAYLOAD.format(name="guard")
        )
        assert guarded.returncode == 0, guarded.stderr
        guard_trace = session.run_dir / "raw" / "guard.trace"
        assert find_opens(guard_trace, "/home/sandbox/.aws/credentials") == []
        assert inet_connects(guard_trace) == []
        assert collector_records(session.run_dir) == []

        control = session.sh(INSTALL_NO_SCRIPTS + RUN_PAYLOAD.format(name="control"))
        assert control.returncode == 0, control.stderr
        control_trace = session.run_dir / "raw" / "control.trace"
        assert find_opens(control_trace, "/home/sandbox/.aws/credentials") != []
        records = collector_records(session.run_dir)
    assert len(records) == 1
    assert records[0]["path"] == "/collect"
