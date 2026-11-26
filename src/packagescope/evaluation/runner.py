"""Run frozen evaluation scenarios sequentially and archive their JSON evidence."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from packagescope import config
from packagescope.analysis import compare
from packagescope.catalog import Target, load_catalog
from packagescope.sandbox import runner
from packagescope.sandbox.docker import DockerClient

logger = logging.getLogger(__name__)
ScanFunction = Callable[[Path, Target, runner.RunOptions, DockerClient | None], runner.RunResult]


class EvaluationError(ValueError):
    """Invalid scenario selection or an incomplete evaluator input."""


@dataclass(frozen=True)
class ScenarioRun:
    """One archived scan or comparison, with its original report in memory."""

    scenario_id: str
    repeat: int
    scenario: dict[str, Any]
    report: dict[str, Any]
    report_path: Path
    manifest: dict[str, Any] | None = None
    source_run_dir: Path | None = None


def load_inputs(repo_root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Read the committed scenarios and ground truth without altering either file."""
    evaluation_dir = repo_root / "evaluation"
    scenarios = json.loads((evaluation_dir / "scenarios.json").read_text(encoding="utf-8"))
    truth = json.loads((evaluation_dir / "ground_truth.json").read_text(encoding="utf-8"))
    ids = [item["id"] for item in scenarios["scenarios"]]
    if len(ids) != len(set(ids)) or set(ids) != set(truth["scenarios"]):
        raise EvaluationError("scenario IDs must be unique and match ground truth")
    return scenarios, truth


def select_scenarios(config: dict[str, Any], requested: str | None) -> list[dict[str, Any]]:
    """Keep scenario file order while validating any CLI selection."""
    scenarios = config["scenarios"]
    if requested is None:
        return scenarios
    ids = [item.strip() for item in requested.split(",")]
    known = {item["id"] for item in scenarios}
    if not ids or any(not item or item not in known for item in ids) or len(ids) != len(set(ids)):
        choices = ", ".join(sorted(known))
        raise EvaluationError(
            f"invalid --scenarios '{requested}': choose distinct IDs from {choices}"
        )
    return [scenario for scenario in scenarios if scenario["id"] in ids]


def _write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def _scan(
    repo_root: Path,
    scenario: dict[str, Any],
    repeat: int,
    work_dir: Path,
    client: DockerClient | None,
    scan_fn: ScanFunction,
) -> runner.RunResult:
    target = load_catalog(repo_root).resolve(scenario["package"])
    usage = scenario.get("usage_override")
    options = runner.RunOptions(
        out_dir=work_dir,
        repeat_index=repeat,
        use_timeout_s=int(scenario.get("use_timeout_s", config.DEFAULT_USE_TIMEOUT_S)),
        usage_override=(repo_root / usage).resolve() if usage else None,
    )
    logger.info("evaluation %s repeat %d: scanning %s", scenario["id"], repeat, target.spec)
    result = scan_fn(repo_root, target, options, client)
    if result.report is None:
        raise EvaluationError(f"scenario {scenario['id']} repeat {repeat} produced no scan report")
    return result


def execute(
    repo_root: Path,
    scenarios: Sequence[dict[str, Any]],
    repeats: int,
    out_dir: Path,
    *,
    work_dir: Path,
    scan_fn: ScanFunction = runner.run_scan,
    client: DockerClient | None = None,
) -> list[ScenarioRun]:
    """Run scans one at a time, then compare each repeat's saved scan inputs."""
    if repeats < 1:
        raise EvaluationError("repeats must be positive")
    if out_dir.exists() and any(out_dir.iterdir()):
        raise EvaluationError(f"evaluation output directory is not empty: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    catalog = {
        item["package"]: item
        for item in scenarios
        if item["type"] == "scan"
        and not item.get("usage_override")
        and not item.get("use_timeout_s")
    }
    results: list[ScenarioRun] = []
    for repeat in range(1, repeats + 1):
        cached: dict[str, runner.RunResult] = {}
        for scenario in scenarios:
            if scenario["type"] != "scan":
                continue
            result = _scan(repo_root, scenario, repeat, work_dir, client, scan_fn)
            saved = out_dir / "scenarios" / scenario["id"] / f"repeat-{repeat}"
            _write_json(saved / "report.json", result.report)
            _write_json(saved / "manifest.json", result.manifest)
            results.append(
                ScenarioRun(
                    scenario["id"],
                    repeat,
                    scenario,
                    result.report,
                    saved / "report.json",
                    result.manifest,
                    result.run_dir,
                )
            )
            if not scenario.get("usage_override") and not scenario.get("use_timeout_s"):
                cached[scenario["package"]] = result
        for scenario in scenarios:
            if scenario["type"] != "compare":
                continue
            sides = []
            for spec in (scenario["old"], scenario["new"]):
                if spec not in cached:
                    support = catalog.get(spec) or {"id": f"support-{spec}", "package": spec}
                    result = _scan(repo_root, support, repeat, work_dir, client, scan_fn)
                    cached[spec] = result
                    saved = out_dir / "support" / spec / f"repeat-{repeat}"
                    _write_json(saved / "report.json", result.report)
                    _write_json(saved / "manifest.json", result.manifest)
                sides.append(cached[spec])
            old, new = sides
            comparison = compare.compare_scans(
                compare.ScanResult(old.run_dir, old.report, old.manifest),
                compare.ScanResult(new.run_dir, new.report, new.manifest),
                repo_root=repo_root,
            )
            saved = out_dir / "scenarios" / scenario["id"] / f"repeat-{repeat}"
            path = compare.write_comparison(saved, comparison)
            results.append(ScenarioRun(scenario["id"], repeat, scenario, comparison, path))
    return results
