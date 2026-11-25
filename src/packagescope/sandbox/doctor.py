"""Environment checks for `packagescope doctor` (CLI-SPEC section 3)."""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

from packagescope import catalog, config
from packagescope.advisory.summary import load_summary
from packagescope.catalog import IntegrityError
from packagescope.sandbox.docker import DockerClient, DockerError
from packagescope.sandbox.runner import hardening_args

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"


@dataclass(frozen=True)
class Check:
    status: str
    message: str

    def line(self) -> str:
        return f"[{self.status}] {self.message}"


def _docker_checks(client: DockerClient) -> list[Check]:
    checks: list[Check] = []
    try:
        checks.append(Check(PASS, f"docker cli found ({client.client_version()})"))
    except DockerError as exc:
        return [Check(FAIL, str(exc))]
    try:
        checks.append(Check(PASS, f"docker daemon reachable ({client.server_version()})"))
    except DockerError as exc:
        return [*checks, Check(FAIL, str(exc))]

    image_id = client.image_id(config.SANDBOX_IMAGE)
    if image_id:
        checks.append(Check(PASS, f"sandbox image present ({image_id[:19]})"))
    else:
        checks.append(
            Check(
                FAIL,
                f"sandbox image {config.SANDBOX_IMAGE} missing -> run 'packagescope env build'",
            )
        )

    network = client.network_inspect(config.SANDBOX_NETWORK)
    if network is None:
        checks.append(
            Check(
                WARN,
                f"network {config.SANDBOX_NETWORK} missing -> created on first scan, or run "
                "'packagescope env up'",
            )
        )
    elif network.get("Internal") is True:
        checks.append(Check(PASS, f"network {config.SANDBOX_NETWORK} present (internal)"))
    else:
        checks.append(
            Check(
                FAIL,
                f"network {config.SANDBOX_NETWORK} is not internal -> run 'packagescope env down' "
                "then 'packagescope env up'",
            )
        )

    if image_id:
        probe_network = config.SANDBOX_NETWORK if network is not None else "none"
        result = client.run(
            [
                "run",
                "--rm",
                "--network",
                probe_network,
                *hardening_args(),
                "--entrypoint",
                "strace",
                config.SANDBOX_IMAGE,
                "-f",
                "-o",
                "/dev/null",
                "true",
            ],
            timeout=60,
        )
        if result.returncode == 0:
            checks.append(Check(PASS, "strace works in sandbox with hardening flags"))
        else:
            detail = (result.stderr or "").strip().splitlines()[-1:] or ["no output"]
            checks.append(
                Check(FAIL, f"strace failed in sandbox: {detail[0]} -> see SANDBOX-SPEC section 3")
            )
    return checks


def _target_checks(repo_root: Path) -> list[Check]:
    checks: list[Check] = []
    cat = catalog.load_catalog(repo_root)
    lock = catalog.load_lock(repo_root)
    for kind, label, hint in (
        ("controlled", "controlled tarballs", "packagescope prep --targets-only"),
        ("real", "vendored tarballs", "packagescope prep"),
    ):
        targets = [t for t in cat.targets if t.kind == kind]
        if not targets:
            checks.append(Check(WARN, f"{label}: none in catalog yet"))
            continue
        missing: list[str] = []
        mismatched: list[str] = []
        for target in targets:
            try:
                catalog.verify_tarball(repo_root, target, lock)
            except IntegrityError as exc:
                if "hash mismatch" in str(exc):
                    mismatched.append(target.spec)
                else:
                    missing.append(target.spec)
        if mismatched:
            checks.append(
                Check(FAIL, f"{label}: hash mismatch for {', '.join(mismatched)} -> run '{hint}'")
            )
        elif missing:
            checks.append(
                Check(WARN, f"{label}: not prepared yet ({', '.join(missing)}) -> run '{hint}'")
            )
        else:
            checks.append(Check(PASS, f"{label} present and match lock ({len(targets)})"))

    registry = [t for t in cat.targets if t.registry]
    unrecorded = [t.spec for t in registry if load_summary(repo_root, t)["status"] != "available"]
    if not registry:
        checks.append(Check(WARN, "advisories: no registry packages in catalog yet"))
    elif unrecorded:
        checks.append(
            Check(
                WARN,
                f"advisories not recorded for {', '.join(unrecorded)} -> run 'packagescope prep'",
            )
        )
    else:
        checks.append(Check(PASS, f"advisories recorded ({len(registry)})"))
    return checks


def _python_checks() -> list[Check]:
    version = ".".join(str(part) for part in sys.version_info[:3])
    checks = [
        Check(PASS, f"python {version}")
        if sys.version_info >= (3, 11)
        else Check(FAIL, f"python {version} is too old -> Python 3.11+ required")
    ]
    if importlib.util.find_spec("jinja2") is not None:
        checks.append(Check(PASS, "jinja2 importable"))
    else:
        checks.append(Check(FAIL, 'jinja2 not importable -> pip install -e ".[dev]"'))
    return checks


def run_checks(client: DockerClient, repo_root: Path | None) -> list[Check]:
    checks = _docker_checks(client)
    if repo_root is None:
        checks.append(Check(WARN, "repository root not found -> target checks skipped"))
    else:
        checks.extend(_target_checks(repo_root))
    checks.extend(_python_checks())
    return checks


def exit_code(checks: list[Check]) -> int:
    return 4 if any(check.status == FAIL for check in checks) else 0
