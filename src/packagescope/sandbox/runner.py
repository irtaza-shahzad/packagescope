"""Run orchestration: run dirs, canary, collector, sandbox container, watchdog, manifest."""

from __future__ import annotations

import json
import logging
import platform
import secrets
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from packagescope import __version__, catalog, config
from packagescope.advisory.summary import load_summary
from packagescope.analysis.assess import Assessment, assess_run
from packagescope.analysis.policy import load_policy
from packagescope.catalog import Target
from packagescope.report import builder
from packagescope.sandbox.docker import DockerClient, DockerError, DockerTimeoutError
from packagescope.trace import events as trace_events

logger = logging.getLogger(__name__)

SCHEMA_VERSION = "1.0"
PHASES = ("install", "use")
IMAGE_INFO_CACHE = ".image-info.json"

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


@dataclass
class RunOptions:
    phases: list[str] = field(default_factory=lambda: list(PHASES))
    install_timeout_s: int = config.DEFAULT_INSTALL_TIMEOUT_S
    use_timeout_s: int = config.DEFAULT_USE_TIMEOUT_S
    out_dir: Path = Path(config.DEFAULT_RUNS_DIR)
    usage_override: Path | None = None
    repeat_index: int = 1
    policy_path: Path | None = None

    @property
    def watchdog_s(self) -> int:
        return self.install_timeout_s + self.use_timeout_s + config.WATCHDOG_MARGIN_S


@dataclass
class RunResult:
    run_id: str
    run_dir: Path
    manifest: dict[str, Any]
    analysis: trace_events.TraceAnalysis | None = None
    assessment: Assessment | None = None
    report: dict[str, Any] | None = None


def utc_now() -> datetime:
    return datetime.now(UTC)


def iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def new_run_id(target: Target, now: datetime | None = None) -> str:
    stamp = (now or utc_now()).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{target.name}-{target.version}-{secrets.token_hex(2)}"


def make_canary(run_id: str) -> str:
    return f"PSCANARY-{run_id}-{secrets.token_hex(8)}"


def prepare_run_dir(
    repo_root: Path, target: Target, run_id: str, options: RunOptions
) -> tuple[Path, Path | None]:
    """Create `<out>/<run_id>/{input,raw/collector}` and copy the inputs.

    Returns the run dir and the usage script that was copied (None if there is none)."""
    out_dir = options.out_dir if options.out_dir.is_absolute() else repo_root / options.out_dir
    run_dir = (out_dir / run_id).resolve()
    (run_dir / "input").mkdir(parents=True)
    (run_dir / "raw" / "collector").mkdir(parents=True)
    shutil.copyfile(repo_root / target.tarball, run_dir / "input" / "package.tgz")
    usage: Path | None = options.usage_override
    if usage is None and target.usage_script:
        usage = repo_root / target.usage_script
    if usage is not None:
        shutil.copyfile(usage, run_dir / "input" / "usage.js")
    return run_dir, usage


def ensure_network(client: DockerClient, name: str = config.SANDBOX_NETWORK) -> str:
    """Create the internal network if missing; refuse to use a non-internal one."""
    network = client.network_inspect(name)
    if network is None:
        client.network_create_internal(name)
        return "created"
    if network.get("Internal") is not True:
        raise DockerError(
            f"network {name} exists but is not internal -> run 'packagescope env down' then "
            "'packagescope env up'"
        )
    return "already present"


def check_network_free(
    client: DockerClient, own: str | None = None, name: str = config.SANDBOX_NETWORK
) -> None:
    """Refuse to scan while another container is attached to the sandbox network.

    Every run's collector answers to the alias `collector`; a second one makes the name resolve
    to two addresses and the sandbox may deliver to the wrong collector (no PS-R4 evidence).
    """
    others = [c for c in client.network_containers(name) if c != own]
    if others:
        raise DockerError(
            f"sandbox network {name} is in use by {', '.join(others)} -> wait for the other "
            "scan to finish (scans cannot run concurrently), or run 'packagescope env down' "
            "to remove leftovers"
        )


def start_collector(client: DockerClient, run_id: str, run_dir: Path) -> tuple[bool, str | None]:
    """Start the per-run collector and wait for READY. Returns (ready, collector_ip)."""
    name = f"{config.CONTAINER_PREFIX}col-{run_id}"
    client.run_detached(collector_args(run_id, run_dir))
    deadline = time.monotonic() + config.COLLECTOR_READY_TIMEOUT_S
    while time.monotonic() < deadline:
        if "READY" in client.logs(name):
            return True, client.inspect_ip(name, config.SANDBOX_NETWORK) or None
        time.sleep(0.2)
    logger.warning("collector %s did not report READY within %s s", name, deadline)
    return False, None


def image_info(client: DockerClient, image_id: str, cache_file: Path) -> dict[str, str | None]:
    """node/npm/strace versions of the image, cached by image ID."""
    cache: dict[str, Any] = {}
    if cache_file.is_file():
        try:
            cache = json.loads(cache_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cache = {}
    if image_id in cache:
        return cache[image_id]
    result = client.run(
        [
            "run",
            "--rm",
            "--network",
            "none",
            "--cap-drop",
            "ALL",
            "--entrypoint",
            "sh",
            config.SANDBOX_IMAGE,
            "-c",
            "node -v; npm -v; strace -V | head -n 1",
        ],
        timeout=60,
    )
    lines = (result.stdout or "").strip().splitlines()
    info: dict[str, str | None] = {
        "node_version": lines[0].strip() if len(lines) > 0 else None,
        "npm_version": lines[1].strip() if len(lines) > 1 else None,
        "strace_version": lines[2].split()[-1] if len(lines) > 2 else None,
    }
    if result.returncode == 0:
        cache[image_id] = info
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(
            json.dumps(cache, indent=2, sort_keys=True), encoding="utf-8", newline="\n"
        )
    return info


def git_commit(repo_root: Path) -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() or None if result.returncode == 0 else None


def _rel(path: Path, base: Path) -> str:
    try:
        return path.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def run_scan(
    repo_root: Path,
    target: Target,
    options: RunOptions,
    client: DockerClient | None = None,
) -> RunResult:
    """Run the requested phases of `target` in a fresh sandbox, then write `manifest.json`,
    `events.jsonl` and `parse_stats.json`."""
    client = client or DockerClient()
    t_total = time.monotonic()
    policy = load_policy(options.policy_path)
    sha256 = catalog.verify_tarball(repo_root, target)
    image_id = client.image_id(config.SANDBOX_IMAGE)
    if not image_id:
        raise DockerError(
            f"sandbox image {config.SANDBOX_IMAGE} missing -> run 'packagescope env build'"
        )
    ensure_network(client)
    check_network_free(client)

    run_id = new_run_id(target)
    run_dir, usage = prepare_run_dir(repo_root, target, run_id, options)
    canary = make_canary(run_id)
    args = sandbox_args(
        run_id,
        run_dir,
        phases=options.phases,
        install_timeout_s=options.install_timeout_s,
        use_timeout_s=options.use_timeout_s,
    )
    sandbox_name = f"{config.CONTAINER_PREFIX}sbx-{run_id}"
    collector_name = f"{config.CONTAINER_PREFIX}col-{run_id}"
    started = utc_now()
    collector_ready, collector_ip = False, None
    watchdog_fired = False
    sandbox_exit: int | None = None
    sandbox_s: float | None = None
    try:
        collector_ready, collector_ip = start_collector(client, run_id, run_dir)
        check_network_free(client, own=collector_name)
        t0 = time.monotonic()
        try:
            result = client.run(args, timeout=options.watchdog_s, input_text=canary + "\n")
            sandbox_exit = result.returncode
            (run_dir / "sandbox.log").write_text(
                f"exit {result.returncode}\n--- stdout\n{result.stdout}\n--- stderr\n"
                f"{result.stderr}\n",
                encoding="utf-8",
                newline="\n",
            )
        except DockerTimeoutError:
            watchdog_fired = True
            logger.warning(
                "watchdog fired after %s s; killing %s", options.watchdog_s, sandbox_name
            )
            client.kill(sandbox_name)
        sandbox_s = round(time.monotonic() - t0, 3)
        client.stop(collector_name)
    finally:
        client.rm_force(sandbox_name)
        client.rm_force(collector_name)

    out_dir = run_dir.parent
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "repeat_index": options.repeat_index,
        "tool": {
            "name": "PackageScope",
            "version": __version__,
            "git_commit": git_commit(repo_root),
        },
        "package": {
            "name": target.name,
            "version": target.version,
            "kind": target.kind,
            "tarball": target.tarball,
            "sha256": sha256,
        },
        "usage_script": (
            {"path": _rel(usage, repo_root), "sha256": catalog.sha256_file(usage)}
            if usage is not None
            else None
        ),
        "phases_requested": list(options.phases),
        "environment": {
            "image": config.SANDBOX_IMAGE,
            "image_id": image_id,
            **image_info(client, image_id, out_dir / IMAGE_INFO_CACHE),
            "docker_version": client.server_version(),
            "host_os": platform.platform(),
            "python_version": platform.python_version(),
        },
        "limits": {
            "install_timeout_s": options.install_timeout_s,
            "use_timeout_s": options.use_timeout_s,
            "watchdog_s": options.watchdog_s,
            "memory": config.SANDBOX_MEMORY,
            "cpus": config.SANDBOX_CPUS,
            "pids_limit": config.SANDBOX_PIDS_LIMIT,
            "file_size_blocks": config.SANDBOX_FILE_SIZE_BLOCKS,
        },
        "network": {
            "name": config.SANDBOX_NETWORK,
            "internal": True,
            "collector_ip": collector_ip,
            "collector_ready": collector_ready,
        },
        "docker_run_args": args,
        "policy": policy.manifest_entry(repo_root),
        "canary": canary,
        "started_at": iso(started),
        "finished_at": iso(utc_now()),
        "sandbox_exit_code": sandbox_exit,
        "sandbox_s": sandbox_s,
        "watchdog_fired": watchdog_fired,
    }
    (run_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    t_analysis = time.monotonic()
    analysis = trace_events.analyze_run(
        run_dir, manifest, policy.endpoint_labels, phases=options.phases
    )
    trace_events.write_analysis(run_dir, analysis)
    assessment = assess_run(run_dir, manifest, analysis, policy)
    durations = {p.phase: p.duration_s for p in assessment.phases}
    timing: dict[str, float | None] = {
        "sandbox_s": sandbox_s,
        "install_s": durations.get("install"),
        "use_s": durations.get("use"),
        "analysis_s": round(time.monotonic() - t_analysis, 3),
        "total_s": round(time.monotonic() - t_total, 3),
    }
    report = builder.build_scan_report(
        manifest,
        assessment,
        registry=target.registry,
        timing=timing,
        advisory=load_summary(repo_root, target),
    )
    builder.write_report(run_dir, report)
    return RunResult(run_id, run_dir, manifest, analysis, assessment, report)


def phase_exit_code(run_dir: Path, phase: str) -> int | None:
    """Exit code recorded by the harness for `phase`, or None if the phase never ran."""
    path = run_dir / "raw" / f"{phase}.exit"
    try:
        return int(path.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return None
