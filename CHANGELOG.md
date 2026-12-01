# Changelog

All notable changes to this project are documented here. Format:
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Changed
- Expanded the live presentation guide into a beginner-friendly 10–15 minute talk track with
  on-screen cues, expected results, plain-language terms, and fallback instructions.
- Simplified the public README and repository description, and stopped tracking the local
  operating instructions file.
- Recorded the published `v1.0.0` tag, verified source archive and remaining owner submission
  steps in the release handoff.

## [1.0.0] - 2026-11-29

### Changed
- Corrected the demo script's S2 credential-read timestamp to match the committed report and
  verified the release guide examples, evaluation figures and candidate archive contents.
- Verified the Docker-stopped fallback, full live demo and preflight on the release laptop.
- Added real Edge screenshots of the S2 report and C1 comparison, with numbered S2 callouts.
- Rehearsed the full demo with registry and proxy endpoints unavailable while the internal Docker
  network remained isolated; Wi-Fi stayed on as agreed with the owner.

### Fixed
- `env up` now recognizes Docker's "network <name> not found" response and recreates the
  internal network after `env down`, while retaining errors for other inspect failures.
- Check out generated fallback HTML with LF line endings on Windows so offline re-rendering
  reproduces the committed files byte for byte ([PR #10](https://github.com/irtaza-shahzad/packagescope/pull/10)).

### Added
- Traceability statuses and submission checklist evidence for implemented requirements, with
  owner submission and final release steps left pending.
- Usage guide with real command output, report-reading steps, exit codes, catalog-extension
  checks and policy customization.
- PowerShell demo helper with preflight, sequential live scenarios, presenter pauses and an
  offline fallback that opens the committed evidence set.
- Offline demo fallback for the recorded lodash advisory example and a copy of the accepted
  evaluation summary, completing the saved demo set.
- Completed Security Analysis discussion of residual risk, coverage limits, lessons and future
  work, tied to the threat model and frozen evaluation evidence.
- As-built architecture documentation, including the final module map, evaluation flow and
  implementation notes linked to security decisions.
- Windows setup guide covering preparation, offline operation and troubleshooting.
- Evaluation console metrics table and expected-versus-observed finding counts in the scenario summary.
- Phase 7 evaluation gate results: five repeats of every scenario, ten measured targets met, and
  a complete Docker test suite with 326 passed and 1 skipped.
- Security Analysis results grounded in the committed five-repeat evaluation metrics and trace evidence.
- Refreshed offline demo reports generated from the accepted evaluation evidence.
- Five-repeat evaluation evidence with all scenario reports, measured metrics and representative
  S2/S3 raw traces under `evaluation/results/final/`.
- `packagescope evaluate` runs the frozen scenarios and writes JSON metrics, a Markdown summary,
  a per-run CSV and archived report evidence, with explicit target checks.
- Evaluation metrics for frozen finding expectations, incomplete runs, repeated-run consistency,
  timing, recorded advisory accuracy, and separate network attempts and deliveries.
- Frozen Phase 7 scenario matrix and finding ground truth, committed before evaluation runs.
- Sequential evaluation scenario runner that reuses each repeat's scans for comparisons and
  archives per-scenario JSON reports without changing frozen inputs.
- Markdown scan reports with phase timeline, separated network attempts and deliveries,
  finding evidence, coverage, and reproducibility details.
- Standalone HTML scan reports with escaped package text, inline styling and collapsible evidence.
- Markdown and HTML version comparisons showing action, finding and advisory changes with
  phase labels and links to both scan reports.
- `packagescope report <dir>` regenerates readable formats from saved JSON without rerunning
  the sandbox; `scan` and `compare` write Markdown and HTML by default.
- Comparison console summaries state when an advisory delta is unknown because a recorded
  audit result is unavailable.
- Offline fallback reports for S1–S4 and C1–C3 with saved JSON, Markdown, HTML and scan manifests.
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
- Security rules PS-R1 (sensitive file access), PS-R2 (network attempt), PS-R3 (unexpected
  program), PS-R4 (confirmed delivery to the local collector, with canary detection in raw,
  URL-encoded and JSON-escaped bodies) and PS-R5 (sensitive read followed by network activity
  in the same process), with deduplicated findings that cite trace and collector log lines.
- Phase status, completeness and verdict: `scan` now ends with `REVIEW_REQUIRED` (exit 1),
  `NO_VIOLATIONS_OBSERVED` (exit 0, only for a complete test) or `INCONCLUSIVE` (exit 3) and
  lists the reasons for any incomplete test.
- `report.json` per run (verdict, findings with evidence, observed actions, network attempts
  versus deliveries, coverage, timing, disclaimer; advisories shown as unavailable until
  Phase 5).
- New console summary for `scan`; `--runs N` prints a consistency line; `-q` prints one line
  per run.
- `packagescope list` shows every catalog version with scenario, tarball and advisory status.
- Controlled versions `datefmt-demo` 1.2.0 (use-time payload) and 1.3.0 (hangs when used),
  and the `failure-crash.js` usage script for failure injection.
- `packagescope compare <old> <new>`: scans both versions (or reuses `--old-run/--new-run`
  directories) and writes `comparison.json` with added, removed and phase-changed actions,
  new/resolved/persisting findings, the verdict change, an advisory delta (filled in Phase 5)
  and a one-sentence headline. The comparison is inconclusive, never "no differences", when
  either run is incomplete. The console summary and `-q` line show the same information.
- Lifecycle-script diff in comparisons (`preinstall`, `install`, `postinstall`, `prepare`, ...),
  read from each tarball's `package.json` on the host without extracting or running anything.
- Four real, dependency-free package versions (lodash 4.17.20/4.17.21 and minimist
  1.2.5/1.2.8), vetted with registry metadata and vendored as hash-locked tarballs.
- JSON Schemas for scan and comparison reports, including required fields and the rule that a
  `NO_VIOLATIONS_OBSERVED` report must have a complete test and exit code 0.
- Recorded `npm audit` snapshots prepared in temporary lockfile-only projects, an offline
  `packagescope advisory` command, and advisory summaries in scans and comparisons. Missing,
  malformed and unpublished results are labelled unavailable.

### Changed
- Version strings now report `1.0.0`; the README has the release quick start and final guide links.
- Removed the obsolete CLI stub dispatch and the advertised but inactive advisory-threshold
  option, keeping the help text aligned with supported behavior.
- `scan` exit codes now follow the verdict instead of always returning 3.
- The collector creates its log file empty at startup, so "no requests" and "collector
  broken" can be told apart (rebuild the image with `packagescope env build`).
- Noise list: `/etc/svc.conf` and `/etc/netsvc.conf` (resolver configuration probed by Node)
  are no longer listed as notable observed actions.
- `packagescope prep` now vendors real packages and records audit data; `packagescope doctor`
  checks that all four vendored hashes and advisory snapshots are usable.

### Fixed
- The canary written to the fake credential files no longer carries a trailing carriage return
  when PackageScope runs on Windows.
- A scan now refuses to start (exit 4) while another container is attached to the sandbox
  network. Two concurrent scans made the name `collector` resolve to both collectors, so a
  payload could deliver to the other run's collector and PS-R4 evidence was lost.

### Security
- The per-run canary is passed to the sandbox on stdin, so it never appears in any process
  environment inside the container.
- Registry metadata checks and script-disabled packing now run from a temporary preparation
  directory; only the vetted tarballs are written to `targets/vendor/`.
