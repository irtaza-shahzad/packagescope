"""Command-line interface: argument parsing, dispatch and exit codes (see CLI-SPEC.md)."""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path

from packagescope import __version__, config
from packagescope.advisory.summary import load_summary
from packagescope.analysis import compare
from packagescope.analysis.policy import PolicyError, load_policy
from packagescope.catalog import CatalogError, IntegrityError, load_catalog, parse_spec, sha256_file
from packagescope.evaluation import metrics as evaluation_metrics
from packagescope.evaluation import outputs as evaluation_outputs
from packagescope.evaluation import runner as evaluation_runner
from packagescope.prep.advisories import record_all
from packagescope.prep.build_targets import build_controlled
from packagescope.prep.vendor import PrepError, vendor_all
from packagescope.report import console, files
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
    cat = load_catalog(repo_root)
    built, lock_changed = build_controlled(repo_root, cat)
    for tarball in built:
        print(f"built   {tarball.path}  sha256 {tarball.sha256[:16]}")
    state = "updated" if lock_changed else "unchanged"
    print(f"lock    {config.LOCK_FILE.as_posix()} {state}")
    if not args.targets_only:
        real = [target for target in cat.targets if target.kind == "real"]
        if not args.skip_vendor:
            for tarball in vendor_all(repo_root, real):
                print(f"vendored {tarball.path}  sha256 {tarball.sha256[:16]}")
        if not args.skip_advisories:
            for spec in record_all(repo_root, real, refresh=args.refresh_advisories):
                print(f"recorded npm audit for {spec}")
    return EXIT_OK


def _cmd_advisory(args: argparse.Namespace) -> int:
    repo_root = _repo_root(args)
    target = load_catalog(repo_root).resolve(args.spec)
    for line in console.advisory_summary(target.spec, load_summary(repo_root, target)):
        print(line)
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


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(Path.cwd()))
    except ValueError:
        return str(path)


def _run_options(args: argparse.Namespace, repeat_index: int = 1) -> runner.RunOptions:
    usage = Path(args.usage).resolve() if args.usage else None
    if usage is not None and not usage.is_file():
        raise CatalogError(f"usage script not found: {args.usage}")
    return runner.RunOptions(
        phases=_parse_phases(args.phases),
        install_timeout_s=args.install_timeout,
        use_timeout_s=args.use_timeout,
        out_dir=Path(args.out),
        usage_override=usage,
        repeat_index=repeat_index,
        policy_path=Path(args.policy).resolve() if args.policy else None,
    )


def _cmd_scan(args: argparse.Namespace) -> int:
    formats = files.parse_formats(args.format)
    repo_root = _repo_root(args)
    target = load_catalog(repo_root).resolve(args.spec)
    _run_options(args)
    client = DockerClient()
    reports: list[dict] = []
    for index in range(1, args.runs + 1):
        options = _run_options(args, repeat_index=index)
        result = runner.run_scan(repo_root, target, options, client)
        if result.report is None:
            raise DockerError(f"run {result.run_id} produced no report")
        report = result.report
        reports.append(report)
        files.render_directory(result.run_dir, formats, repo_root)
        preferred = (
            "report.html"
            if "html" in formats
            else "report.md"
            if "md" in formats
            else "report.json"
        )
        report_path = _display_path(result.run_dir / preferred)
        if args.quiet:
            print(console.quiet_line(target.spec, report, report_path))
            continue
        if index > 1:
            print()
        for line in console.scan_summary(target.spec, report, report_path):
            print(line)
    if len(reports) > 1 and not args.quiet:
        print()
        print(console.consistency_line(reports))
    return console.combined_exit_code([r["exit_code"] for r in reports])


def _compare_side(
    args: argparse.Namespace,
    repo_root: Path,
    spec: str,
    run_dir: str | None,
    client: DockerClient | None,
) -> compare.ScanResult:
    name, version = parse_spec(spec)
    if run_dir is not None:
        scan = compare.load_scan(Path(run_dir))
        if (scan.name, scan.version) != (name, version):
            raise compare.CompareError(
                f"{run_dir} holds a scan of {scan.name}@{scan.version}, not {spec}"
            )
        return scan
    target = load_catalog(repo_root).resolve(spec)
    result = runner.run_scan(repo_root, target, _run_options(args), client or DockerClient())
    if result.report is None:
        raise DockerError(f"run {result.run_id} produced no report")
    files.render_directory(result.run_dir, files.parse_formats(args.format), repo_root)
    if not args.quiet:
        preferred = (
            "report.html"
            if "html" in files.parse_formats(args.format)
            else "report.md"
            if "md" in files.parse_formats(args.format)
            else "report.json"
        )
        report_path = _display_path(result.run_dir / preferred)
        print(console.quiet_line(spec, result.report, report_path))
    return compare.ScanResult(result.run_dir, result.report, result.manifest)


def _cmd_compare(args: argparse.Namespace) -> int:
    formats = files.parse_formats(args.format)
    repo_root = _repo_root(args)
    old_name, _ = parse_spec(args.old_spec)
    new_name, _ = parse_spec(args.new_spec)
    if old_name != new_name:
        raise CatalogError(f"both specs must name the same package (got {old_name} and {new_name})")
    if args.runs != 1:
        raise CatalogError("compare scans each version once; use 'scan --runs N' for repeats")
    _run_options(args)
    client = None if args.old_run and args.new_run else DockerClient()
    old = _compare_side(args, repo_root, args.old_spec, args.old_run, client)
    new = _compare_side(args, repo_root, args.new_spec, args.new_run, client)
    comparison = compare.compare_scans(old, new, repo_root=repo_root)
    out = Path(args.out) if Path(args.out).is_absolute() else repo_root / args.out
    name = compare.comparison_dir_name(new.name, old.version, new.version)
    path = compare.write_comparison(out / name, comparison)
    files.render_directory(path.parent, formats, repo_root)
    preferred = (
        "comparison.html"
        if "html" in formats
        else "comparison.md"
        if "md" in formats
        else "comparison.json"
    )
    report_path = _display_path(path.parent / preferred)
    if args.quiet:
        print(console.compare_quiet_line(comparison, report_path))
    else:
        for line in console.compare_summary(comparison, report_path):
            print(line)
    return int(comparison["exit_code"])


def _cmd_report(args: argparse.Namespace) -> int:
    formats = files.parse_formats(args.format)
    for path in files.render_directory(Path(args.dir), formats):
        print(f"wrote {_display_path(path)}")
    return EXIT_OK


def _cmd_evaluate(args: argparse.Namespace) -> int:
    repo_root = _repo_root(args)
    scenarios, truth = evaluation_runner.load_inputs(repo_root)
    selected = evaluation_runner.select_scenarios(scenarios, args.scenarios)
    repeats = args.runs or scenarios["runs_default"]
    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = (
        Path(args.out).resolve() if args.out else repo_root / "evaluation" / "results" / timestamp
    )
    if out_dir.exists() and any(out_dir.iterdir()):
        raise evaluation_runner.EvaluationError(
            f"evaluation output directory is not empty: {out_dir}"
        )
    git_result = subprocess.run(
        ["git", "-c", f"safe.directory={repo_root.as_posix()}", "rev-parse", "HEAD"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if git_result.returncode != 0:
        raise DockerError(f"cannot record evaluation commit: {git_result.stderr.strip()}")
    client = DockerClient()
    image_id = client.image_id(config.SANDBOX_IMAGE)
    if not image_id:
        raise DockerError(
            f"sandbox image {config.SANDBOX_IMAGE} is missing -> run 'packagescope env build'"
        )
    input_sha256 = {
        name: sha256_file(repo_root / "evaluation" / name)
        for name in ("scenarios.json", "ground_truth.json")
    }
    results = evaluation_runner.execute(
        repo_root,
        selected,
        repeats,
        out_dir,
        work_dir=repo_root / "runs" / f"evaluate-{timestamp}",
        client=client,
    )
    computed = evaluation_metrics.compute(
        repo_root,
        results,
        truth,
        repeats=repeats,
        git_commit=git_result.stdout.strip(),
        policy_sha256=load_policy().sha256,
        image_id=image_id,
        input_sha256=input_sha256,
    )
    checks = evaluation_outputs.write_outputs(out_dir, results, computed)
    print(f"evaluation {out_dir}")
    print("metric | value")
    print("-------|------")
    for key, value in sorted(computed["totals"].items()):
        print(f"{key.replace('_', ' ')} | {value}")
    print("target | result")
    print("-------|-------")
    for key, value in checks.items():
        state = "not evaluated" if value is None else "met" if value else "missed"
        print(f"{key.replace('_', ' ')} | {state}")
    return EXIT_REVIEW_REQUIRED if any(value is False for value in checks.values()) else EXIT_OK


def _cmd_list(args: argparse.Namespace) -> int:
    repo_root = _repo_root(args)
    rows = []
    for target in load_catalog(repo_root).targets:
        if not target.registry:
            advisory = "not published"
        elif target.advisory and (repo_root / target.advisory).is_file():
            advisory = "recorded"
        else:
            advisory = "not recorded"
        rows.append(
            {
                "package": target.name,
                "version": target.version,
                "kind": target.kind,
                "scenario": target.scenario or "-",
                "tarball": "yes" if (repo_root / target.tarball).is_file() else "no",
                "advisory": advisory,
            }
        )
    for line in console.list_table(rows):
        print(line)
    return EXIT_OK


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
    "advisory": _cmd_advisory,
    "compare": _cmd_compare,
    "doctor": _cmd_doctor,
    "env": _cmd_env,
    "evaluate": _cmd_evaluate,
    "list": _cmd_list,
    "prep": _cmd_prep,
    "report": _cmd_report,
    "scan": _cmd_scan,
}


def _dispatch(args: argparse.Namespace) -> int:
    handler = HANDLERS.get(args.command, _not_implemented)
    try:
        return handler(args)
    except (
        CatalogError,
        compare.CompareError,
        files.ReportError,
        evaluation_runner.EvaluationError,
    ) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except (config.RepoRootError, IntegrityError, DockerError, PolicyError, PrepError) as exc:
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
