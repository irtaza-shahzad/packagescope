"""Run orchestration: run dirs, canary, collector, sandbox container, watchdog, manifest."""

from __future__ import annotations

from pathlib import Path

from packagescope import config

# Verified in Phase 1 (ADR-0001): strace works with the full hardening below, so neither
# pre-approved fallback (--cap-add SYS_PTRACE, seccomp=unconfined) is used.
STRACE_FALLBACK_ARGS: tuple[str, ...] = ()


def hardening_args() -> list[str]:
    """Security flags shared by the sandbox container and the doctor's strace probe."""
    return [
        "--init",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--memory",
        config.SANDBOX_MEMORY,
        "--memory-swap",
        config.SANDBOX_MEMORY,
        "--cpus",
        f"{config.SANDBOX_CPUS:g}",
        "--pids-limit",
        str(config.SANDBOX_PIDS_LIMIT),
        *STRACE_FALLBACK_ARGS,
    ]


def sandbox_args(
    run_id: str,
    run_dir: Path,
    *,
    phases: list[str],
    install_timeout_s: int,
    use_timeout_s: int,
    image: str = config.SANDBOX_IMAGE,
    network: str = config.SANDBOX_NETWORK,
) -> list[str]:
    """`docker run` arguments for the sandbox container (SANDBOX-SPEC section 3).

    The canary is not part of the arguments: it is written to the container's stdin."""
    run_dir = run_dir.resolve()
    return [
        "run",
        "--rm",
        "-i",
        "--name",
        f"{config.CONTAINER_PREFIX}sbx-{run_id}",
        "--network",
        network,
        *hardening_args(),
        "-e",
        f"PS_PHASES={','.join(phases)}",
        "-e",
        f"PS_INSTALL_TIMEOUT={install_timeout_s}",
        "-e",
        f"PS_USE_TIMEOUT={use_timeout_s}",
        "-v",
        f"{run_dir / 'input'}:/input:ro",
        "-v",
        f"{run_dir / 'raw'}:/out",
        image,
    ]


def collector_args(
    run_id: str,
    run_dir: Path,
    *,
    image: str = config.SANDBOX_IMAGE,
    network: str = config.SANDBOX_NETWORK,
) -> list[str]:
    """Arguments after `docker run -d` for the per-run collector (SANDBOX-SPEC section 6)."""
    run_dir = run_dir.resolve()
    return [
        "--rm",
        "--name",
        f"{config.CONTAINER_PREFIX}col-{run_id}",
        "--network",
        network,
        "--network-alias",
        "collector",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--memory",
        config.COLLECTOR_MEMORY,
        "--pids-limit",
        str(config.COLLECTOR_PIDS_LIMIT),
        "-v",
        f"{run_dir / 'raw' / 'collector'}:/out",
        "--entrypoint",
        "node",
        image,
        "/opt/packagescope/collector.js",
    ]
