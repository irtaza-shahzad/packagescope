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
