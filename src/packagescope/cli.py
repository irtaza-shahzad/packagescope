"""Command-line interface: argument parsing, dispatch and exit codes (see CLI-SPEC.md)."""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from packagescope import __version__, config
from packagescope.analysis.policy import PolicyError
from packagescope.catalog import CatalogError, IntegrityError, load_catalog
from packagescope.prep.build_targets import build_controlled
from packagescope.sandbox import doctor, runner
from packagescope.sandbox.docker import DockerClient, DockerError

EXIT_OK = 0
EXIT_REVIEW_REQUIRED = 1
EXIT_USAGE = 2
EXIT_INCONCLUSIVE = 3
EXIT_ENVIRONMENT = 4

SEVERITIES = ("low", "moderate", "high", "critical")

# Phase in which each stub command gets its real implementation (docs/plan/ROADMAP.md).
PLANNED_PHASE = {
    "doctor": 1,
    "env": 1,
    "prep": 1,
    "list": 3,
    "scan": 3,
    "compare": 4,
    "advisory": 5,
    "report": 6,
    "evaluate": 7,
}


def _positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected a positive integer, got '{value}'") from None
    if number < 1:
        raise argparse.ArgumentTypeError(f"expected a positive integer, got '{value}'")
    return number


def _add_run_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--runs", type=_positive_int, default=1, metavar="N", help="repeat N times (default: 1)"
    )
    parser.add_argument(
        "--out",
        default=config.DEFAULT_RUNS_DIR,
        metavar="DIR",
        help=f"parent directory for run dirs (default: {config.DEFAULT_RUNS_DIR})",
    )
    parser.add_argument(
        "--format",
        default=config.DEFAULT_FORMATS,
        metavar="LIST",
        help=f"json, md, html; json is always written (default: {config.DEFAULT_FORMATS})",
    )
    parser.add_argument(
        "--install-timeout",
        type=_positive_int,
        default=config.DEFAULT_INSTALL_TIMEOUT_S,
        metavar="S",
        help=f"install-phase limit in seconds (default: {config.DEFAULT_INSTALL_TIMEOUT_S})",
    )
    parser.add_argument(
        "--use-timeout",
        type=_positive_int,
        default=config.DEFAULT_USE_TIMEOUT_S,
        metavar="S",
        help=f"use-phase limit in seconds (default: {config.DEFAULT_USE_TIMEOUT_S})",
    )
    parser.add_argument(
        "--usage", metavar="PATH", help="override the catalog usage script (runs only in sandbox)"
    )
    parser.add_argument("--policy", metavar="PATH", help="alternative policy TOML")
    parser.add_argument(
        "--phases",
        default=config.DEFAULT_PHASES,
        metavar="LIST",
        help=f"phases to run: install, use or both (default: {config.DEFAULT_PHASES})",
    )
    parser.add_argument(
        "--fail-on-advisories",
        choices=SEVERITIES,
        metavar="SEV",
        help="exit 1 if advisories with severity >= SEV exist (low, moderate, high, critical)",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="packagescope",
        description=(
            "Review npm packages with recorded advisories and sandboxed behaviour monitoring."
        ),
    )
    parser.add_argument("--version", action="store_true", help="print the version and exit")
    verbosity = parser.add_mutually_exclusive_group()
    verbosity.add_argument("-v", "--verbose", action="store_true", help="DEBUG logging to stderr")
    verbosity.add_argument(
        "-q", "--quiet", action="store_true", help="only the final summary line and errors"
    )
    parser.add_argument("--repo-root", metavar="PATH", help="override repository root discovery")

    sub = parser.add_subparsers(dest="command", metavar="<command>")

    sub.add_parser("doctor", help="check the environment (Docker, image, network, targets)")

    env = sub.add_parser("env", help="manage the sandbox image and network")
    env_sub = env.add_subparsers(dest="env_action", metavar="<action>", required=True)
    env_build = env_sub.add_parser("build", help="build the sandbox image")
    env_build.add_argument("--no-cache", action="store_true", help="build without layer cache")
    env_sub.add_parser("up", help="create the internal sandbox network")
    env_sub.add_parser("down", help="remove packagescope containers and the network")
    env_sub.add_parser("status", help="show image, network and running containers")

    prep = sub.add_parser("prep", help="host-side preparation of targets and advisories")
    prep.add_argument("--targets-only", action="store_true", help="only build controlled tarballs")
    prep.add_argument("--skip-vendor", action="store_true", help="do not vendor real tarballs")
    prep.add_argument("--skip-advisories", action="store_true", help="do not record advisories")
    prep.add_argument(
        "--refresh-advisories", action="store_true", help="re-record existing advisories"
    )

    sub.add_parser("list", help="list catalog packages, tarballs and advisory status")

    scan = sub.add_parser("scan", help="scan one package version in the sandbox")
    scan.add_argument("spec", metavar="name@version", help="package spec from the catalog")
    _add_run_options(scan)

    compare = sub.add_parser("compare", help="compare two versions of a package")
    compare.add_argument("old_spec", metavar="name@old", help="older package spec")
    compare.add_argument("new_spec", metavar="name@new", help="newer package spec")
    _add_run_options(compare)
    compare.add_argument("--old-run", metavar="DIR", help="reuse an existing scan dir (old)")
    compare.add_argument("--new-run", metavar="DIR", help="reuse an existing scan dir (new)")

    report = sub.add_parser("report", help="re-render a report or comparison from its JSON")
    report.add_argument("dir", metavar="DIR", help="run or comparison directory")
    report.add_argument(
        "--format",
        default="md,html",
        metavar="LIST",
        help="comma list of md, html (default: md,html)",
    )

    advisory = sub.add_parser("advisory", help="show recorded advisories for a package version")
    advisory.add_argument("spec", metavar="name@version", help="package spec from the catalog")

    evaluate = sub.add_parser("evaluate", help="run evaluation scenarios and compute metrics")
    evaluate.add_argument(
        "--runs",
        type=_positive_int,
        metavar="N",
        help="repeats per scenario (default: from scenarios.json)",
    )
    evaluate.add_argument("--scenarios", metavar="LIST", help="comma list of scenario IDs")
    evaluate.add_argument("--out", metavar="DIR", help="results directory")

    return parser


def _configure_logging(args: argparse.Namespace) -> None:
    if args.verbose:
        level = logging.DEBUG
    elif args.quiet:
        level = logging.ERROR
    else:
        level = logging.WARNING
    logging.basicConfig(
        level=level, stream=sys.stderr, format="%(levelname)s %(name)s: %(message)s"
    )


def _not_implemented(args: argparse.Namespace) -> int:
    phase = PLANNED_PHASE[args.command]
    print(f"{args.command}: not implemented yet (planned in Phase {phase})", file=sys.stderr)
    return EXIT_ENVIRONMENT


def _repo_root(args: argparse.Namespace) -> Path:
    return config.find_repo_root(override=args.repo_root)


def _cmd_prep(args: argparse.Namespace) -> int:
    repo_root = _repo_root(args)
    built, lock_changed = build_controlled(repo_root, load_catalog(repo_root))
    for tarball in built:
        print(f"built   {tarball.path}  sha256 {tarball.sha256[:16]}")
    state = "updated" if lock_changed else "unchanged"
    print(f"lock    {config.LOCK_FILE.as_posix()} {state}")
    if not args.targets_only:
        print(
            "prep: vendoring real packages and recording advisories are not implemented yet "
            "(planned in Phase 5)",
            file=sys.stderr,
        )
    return EXIT_OK


def _cmd_doctor(args: argparse.Namespace) -> int:
    try:
        repo_root: Path | None = _repo_root(args)
    except config.RepoRootError:
        repo_root = None
    checks = doctor.run_checks(DockerClient(), repo_root)
    for check in checks:
        print(check.line())
    return doctor.exit_code(checks)


def _parse_phases(value: str) -> list[str]:
    phases = [p.strip() for p in value.split(",") if p.strip()]
    if not phases or any(p not in runner.PHASES for p in phases):
        raise CatalogError(f"invalid --phases '{value}': expected install, use or install,use")
    return [p for p in runner.PHASES if p in phases]


def _phase_line(run_dir: Path, phase: str, requested: list[str]) -> str:
    if phase not in requested:
        return "not requested"
    code = runner.phase_exit_code(run_dir, phase)
    if code is None:
        return "did not run"
    meaning = {0: "completed", 124: "timed out", 137: "killed after timeout"}.get(code, "failed")
    return f"exit {code} ({meaning})"


def _event_lines(result: runner.RunResult) -> list[str]:
    analysis = result.analysis
    if analysis is None:
        return ["Events:     not analysed"]
    counts = analysis.counts()
    lines: list[str] = []
    for phase in runner.PHASES:
        label = f"Events {phase}:".ljust(16)
        if phase not in counts:
            lines.append(f"{label}no trace")
            continue
        c = counts[phase]
        stats = analysis.stats[phase]
        lines.append(
            f"{label}file {c['file']}, network {c['network']}, process {c['process']}"
            f"  (trace: {stats.lines} lines, {stats.unparsed} unparsed)"
        )
    return lines


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(Path.cwd()))
    except ValueError:
        return str(path)


def _cmd_scan(args: argparse.Namespace) -> int:
    repo_root = _repo_root(args)
    target = load_catalog(repo_root).resolve(args.spec)
    phases = _parse_phases(args.phases)
    usage = Path(args.usage).resolve() if args.usage else None
    if usage is not None and not usage.is_file():
        raise CatalogError(f"usage script not found: {args.usage}")
    policy_path = Path(args.policy).resolve() if args.policy else None
    client = DockerClient()
    for index in range(1, args.runs + 1):
        options = runner.RunOptions(
            phases=phases,
            install_timeout_s=args.install_timeout,
            use_timeout_s=args.use_timeout,
            out_dir=Path(args.out),
            usage_override=usage,
            repeat_index=index,
            policy_path=policy_path,
        )
        result = runner.run_scan(repo_root, target, options, client)
        collector_file = result.run_dir / "raw" / "collector" / "collector.jsonl"
        requests = (
            len(collector_file.read_text(encoding="utf-8").splitlines())
            if collector_file.is_file()
            else 0
        )
        manifest = result.manifest
        print(f"PackageScope scan: {target.spec}  (run {result.run_id})")
        print(f"Install:    {_phase_line(result.run_dir, 'install', phases)}")
        print(f"Use:        {_phase_line(result.run_dir, 'use', phases)}")
        print(f"Collector:  {requests} request(s) received")
        for line in _event_lines(result):
            print(line)
        if manifest["watchdog_fired"]:
            print("Watchdog:   FIRED - sandbox was killed")
        print("Verdict:    INCONCLUSIVE (security rules arrive in Phase 3)")
        print(f"Run dir:    {_display_path(result.run_dir)}")
        print(f"Time:       {manifest['sandbox_s']} s (sandbox)")
    return EXIT_INCONCLUSIVE


def _cmd_env(args: argparse.Namespace) -> int:
    client = DockerClient()
    action = args.env_action
    if action == "build":
        context = _repo_root(args) / config.SANDBOX_CONTEXT
        client.build(context, config.SANDBOX_IMAGE, no_cache=args.no_cache, stream=True)
        print(f"image   {config.SANDBOX_IMAGE} {client.image_id(config.SANDBOX_IMAGE)}")
    elif action == "up":
        state = runner.ensure_network(client)
        print(f"network {config.SANDBOX_NETWORK} (internal) {state}")
    elif action == "down":
        containers = client.list_containers(config.CONTAINER_PREFIX)
        for name in containers:
            client.rm_force(name)
        client.network_remove(config.SANDBOX_NETWORK)
        print(f"removed {len(containers)} container(s) and network {config.SANDBOX_NETWORK}")
    elif action == "status":
        image_id = client.image_id(config.SANDBOX_IMAGE)
        network = client.network_inspect(config.SANDBOX_NETWORK)
        if network is None:
            network_state = "missing"
        else:
            network_state = "internal" if network.get("Internal") else "NOT internal"
        containers = client.list_containers(config.CONTAINER_PREFIX)
        print(f"image      {config.SANDBOX_IMAGE} {image_id or 'missing'}")
        print(f"network    {config.SANDBOX_NETWORK} {network_state}")
        print(f"containers {', '.join(containers) if containers else 'none'}")
    return EXIT_OK


HANDLERS: dict[str, Callable[[argparse.Namespace], int]] = {
    "doctor": _cmd_doctor,
    "env": _cmd_env,
    "prep": _cmd_prep,
    "scan": _cmd_scan,
}


def _dispatch(args: argparse.Namespace) -> int:
    handler = HANDLERS.get(args.command, _not_implemented)
    try:
        return handler(args)
    except CatalogError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except (config.RepoRootError, IntegrityError, DockerError, PolicyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_ENVIRONMENT


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else EXIT_USAGE

    if args.version:
        print(f"packagescope {__version__}")
        return EXIT_OK
    if args.command is None:
        parser.print_help(sys.stderr)
        return EXIT_USAGE

    _configure_logging(args)
    return _dispatch(args)
