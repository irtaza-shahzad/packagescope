# Work Log (append-only)

Newest entry at the **bottom**. Never rewrite past entries; add a correction entry instead.
Every agent session ends with an entry (AGENTS.md §9).

## Entry template

```markdown
### YYYY-MM-DD HH:MM (UTC+5) — Phase <n> — <agent/model or "owner">

**Goal of session:** ...

**Done:**
- ...

**Files changed:** `path/a.py`, `path/b.md`

**Tests / checks run (paste summary lines):**
- `pytest` -> `42 passed, 3 skipped in 2.1s`
- `pytest --docker -k p1` -> `6 passed in 48s`
- `ruff check .` -> `All checks passed!`

**Decisions / spec changes:** ... (link ADRs)

**Open issues / risks:** ...

**Next step:** ...
```

---

### 2026-11-25 09:30 (UTC+5) — Planning — planning agent

**Goal of session:** Turn the approved proposal into a complete, agent-ready project plan.

**Done:**
- Read `docs/course/project-proposal.pdf` and `term-project-brief.docx`; created verbatim Markdown transcripts.
- Moved the original course files into `docs/course/` (renamed `project-proposal.pdf`, `term-project-brief.docx`).
- Wrote PRD, scope decisions, requirements, traceability, architecture and specs (sandbox, rules, data contracts, CLI, target packages, layout), ADR-0001..0007, roadmap, status, risks, phase files 0–8, test strategy, evaluation plan, threat model, safety policy, security-analysis skeleton, demo script, viva Q&A, submission checklist, glossary, root README, AGENTS.md, CHANGELOG, git config files, PR template.

**Files changed:** all files under `docs/`, plus `README.md`, `AGENTS.md`, `CHANGELOG.md`, `.gitignore`, `.gitattributes`, `.editorconfig`, `.github/pull_request_template.md`.

**Tests / checks run:** none (no code yet).

**Decisions / spec changes:** ADR-0001..0007 accepted as design baseline.

**Open issues / risks:** strace permissions under Docker Desktop are unverified (R-01); npm offline behaviour unverified (R-02). Both are Phase 1 verification items.

**Next step:** Owner creates the GitHub repo; agent starts Phase 0.

### 2026-11-25 09:50 (UTC+5) — Planning — planning agent

**Goal of session:** Define the commit/PR workflow and create the GitHub repository.

**Done:**
- Added `docs/plan/GIT-WORKFLOW.md`: branch model, commit after every task (and at least hourly), check levels A/B/C before commits, `Checks:` line in commit messages, draft-PR-per-phase process, owner merges with merge commits only, no force-push/rewrites, how to go back to any task or milestone.
- Wired the workflow into `AGENTS.md` (rule 10, cheat sheet, §8, §9, definition of done), every phase file's exit gate ("Delivery"), the PR template, `ROADMAP.md` §6, `TEST-STRATEGY.md` §3.1, docs index.
- `git init -b main` in `Project/`; initial commit `5b7e934` (the only direct commit to `main`).
- Created private repo <https://github.com/irtaza-shahzad/packagescope> via the GitHub API (squash/rebase merges disabled, merge commits only, delete branch on merge); pushed `main`.
- Installed GitHub CLI 2.105.0 (portable) to `%LOCALAPPDATA%\Programs\gh\bin`, added to user PATH, authenticated as `irtaza-shahzad`.
- This update is delivered as PR from `docs/repo-setup`.

**Files changed:** `docs/plan/STATUS.md`, `docs/plan/GIT-WORKFLOW.md`, `docs/plan/RISKS.md`, `docs/plan/WORKLOG.md`, `AGENTS.md`, `CHANGELOG.md`.

**Tests / checks run:** n/a (documentation only); markdown link check passed.

**Decisions / spec changes:** STATUS D1 and D2 decided.

**Open issues / risks:** R-17 — the parent "Information Security" repo still tracks some old `Project/` files; owner to add `Project/` to its `.gitignore` and untrack.

**Next step:** Owner merges PR `docs/repo-setup`; agent starts Phase 0 on `phase/0-bootstrap`.

### 2026-11-25 10:00 (UTC+5) — Planning — planning agent

**Goal of session:** Apply owner decisions and tidy repositories (owner asked the agent to merge).

**Done:**
- Merged PR #1 (merge commit `0ffffdf`) on the owner's instruction.
- Parent "Information Security" repo: added `/Project/` to `.gitignore`, untracked old `Project/` files, committed `1b29d99` and pushed. Other uncommitted work in the parent repo was left untouched.
- Recorded owner decisions: D3 no license file; D4 no AI-assistance disclosure section; D5 `seccomp=unconfined` accepted as last-resort strace fallback for the sandbox container only. Updated STATUS, SANDBOX-SPEC §3, PHASE-1 gate, PHASE-8 P8.8, ROADMAP, RISKS (R-01, R-17), REPOSITORY-LAYOUT, SUBMISSION-CHECKLIST, SECURITY-ANALYSIS, VIVA-QA, PRD.

**Files changed:** see commit on `docs/owner-decisions`.

**Tests / checks run:** markdown link check.

**Next step:** Phase 0 on `phase/0-bootstrap`.

### 2026-11-25 10:10 (UTC+5) — Phase 0 — Phase 0 agent

**Goal of session:** Complete Phase 0 (bootstrap and tooling) and bring it to gate review.

**Done:**
- P0.1–P0.7 committed one task per commit on `phase/0-bootstrap` (`838cd98`, `a4dff4b`, `58f9a79`, `cc5d2eb`, `53a27cc`, `a9ef982`, plus this docs commit); draft [PR #3](https://github.com/irtaza-shahzad/packagescope/pull/3) opened after P0.1.
- CLI skeleton declares every subcommand and option from CLI-SPEC; stubs print `<command>: not implemented yet (planned in Phase N)` and exit 4. argparse errors are caught in `main()` and returned as exit 2 (no `SystemExit` escapes).
- `config.py` now holds the shared constants (image, network, container prefix, default timeouts, watchdog margin, default formats/phases) used as CLI defaults.

**Files changed:** `pyproject.toml`, `src/packagescope/**`, `tests/**`, `targets/{vendor,advisories}/.gitkeep`, `evaluation/results/final/.gitkeep`, `.github/workflows/ci.yml`, `scripts/setup.ps1`, `README.md`, `CHANGELOG.md`, `docs/plan/STATUS.md`, `docs/plan/WORKLOG.md`.

**Tests / checks run (paste summary lines):**
- `pytest -q` -> `28 passed` (T-P0-01..05 plus usage-error, ASCII-output and `python -m` checks)
- `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `already formatted`
- GitHub Actions `ci` on Python 3.11 and 3.13 -> success (push and pull_request runs)
- `scripts/setup.ps1` in Windows PowerShell 5.1 on a fresh clone: venv created, install OK, `packagescope --version` -> `packagescope 0.1.0.dev0`, `scan x@1.0.0` -> Phase 3 message, exit 4, `pytest` 28 passed; re-run on existing venv OK
- T-P0-05 sanity: a planted CRLF file under `sandbox/` made the test fail as intended (file removed)

**Decisions / spec changes (small, within spec):**
- `pyproject.toml` adds `addopts = "-p pytester"` (needed by T-P0-04) and `authors`.
- `tests/`, `tests/unit/`, `tests/integration/`, `tests/e2e/` are packages (`__init__.py`) so test files with the same basename in different folders do not collide.
- `prep` also declares `--refresh-advisories` (named in CLI-SPEC prose); `report --format` defaults to `md,html` (CLI-SPEC gives no default).
- Stub phase mapping: doctor/env/prep -> 1, list/scan -> 3, compare -> 4, advisory -> 5, report -> 6, evaluate -> 7. Phase 1 replaces the `scan` stub with an install-only scan.

**Open issues / risks:** none new. Files written on Windows have CRLF in the working copy until git renormalises them; T-P0-05 will catch this for `sandbox/` in Phase 1.

**Next step:** Owner verifies and merges PR #3; agent starts Phase 1 on `phase/1-sandbox`.
