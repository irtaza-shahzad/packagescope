# Changelog

All notable changes to this project are documented here. Format:
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added
- Project plan and documentation set: PRD, scope decisions, requirements and traceability,
  architecture and specifications, ADR-0001..0007, roadmap, status tracker, work log, risk
  register, phase files 0–8, test strategy, evaluation plan, threat model, safety policy,
  security-analysis skeleton, demo script, viva Q&A, submission checklist, glossary.
- Agent operating manual (`AGENTS.md`).
- Repository configuration: `.gitignore`, `.gitattributes`, `.editorconfig`, PR template.
- Git and pull-request workflow (`docs/plan/GIT-WORKFLOW.md`): task-level commits after checks,
  PR per phase, merge commits only.
- Python package skeleton (`src/packagescope`, version 0.1.0.dev0) installable with
  `pip install -e ".[dev]"`; ruff and pytest configuration in `pyproject.toml`.
- CLI skeleton (`packagescope`, `python -m packagescope`) with `--version`, `-v/-q`,
  `--repo-root` and every subcommand from CLI-SPEC declared; unimplemented commands exit 4 and
  name the phase that implements them.
- Test harness: `--docker` option that skips Docker-marked tests by default; Phase 0 smoke
  and repository-hygiene tests.
- GitHub Actions CI: ruff and pytest on Python 3.11 and 3.13.
- `scripts/setup.ps1` for Windows PowerShell 5.1+ setup.
- Sandbox image (`sandbox/image`): Node 22 + strace, non-root user, harness that installs and
  uses a package under `strace --seccomp-bpf`, per-run local collector.
- `packagescope env build|up|down|status` and `packagescope doctor` with remediation hints.
- Controlled test package `datefmt-demo` 1.0.0 (benign) and 1.1.0 (guarded install-time
  payload), catalog, usage script, and `packagescope prep --targets-only` with deterministic,
  hash-locked tarballs.
- `packagescope scan <name@version>`: runs install and use phases in a fresh offline sandbox and
  writes a run directory (`manifest.json`, raw traces, collector log). Analysis is not yet
  implemented, so it reports `INCONCLUSIVE` (exit 3).
- Real strace fixtures for 1.0.0 and 1.1.0; Docker integration and end-to-end tests
  (`pytest --docker`).
- strace parser and event model: every scan now writes `events.jsonl` (file, process and
  network events attributed to the program that caused them, with the evidence line from the
  raw trace) and `parse_stats.json`; `scan` prints event counts per phase.
- Default policy file (`src/packagescope/policy/default_policy.toml`) with sensitive-file
  patterns, program allowlists, endpoint labels and noise prefixes; `--policy` selects another
  file and the manifest records the policy's path and SHA-256.
- Observed-action aggregation (deduplicated per phase by signature) as input for rules and
  version comparison.

### Security
- The per-run canary is passed to the sandbox on stdin, so it never appears in any process
  environment inside the container.
