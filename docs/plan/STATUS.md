# Project Status — single source of truth

> **Agents:** read this first, update it last (AGENTS.md §9). Keep it short and current; history
> goes to [`WORKLOG.md`](WORKLOG.md).

| Field | Value |
|---|---|
| **Last updated** | 2026-11-25 09:50 (UTC+5) by planning agent |
| **Repository** | <https://github.com/irtaza-shahzad/packagescope> (private; merge commits only) |
| **Current phase** | **Phase 0 — Repository bootstrap and tooling** ([spec](phases/PHASE-0-bootstrap.md)) |
| **Phase state** | Not started |
| **Current branch / PR** | — (next: `phase/0-bootstrap`, draft PR after first commit) |
| **Latest tag** | — |
| **Days left to submission** | 4 (submission Sun 29 Nov) |
| **Next action** | Owner: merge PR `docs/repo-setup`. Agent: from updated `main`, create `phase/0-bootstrap` and start task P0.1 ([GIT-WORKFLOW](GIT-WORKFLOW.md) §4) |

## Milestones

| ID | Name | Target | Status | Tag |
|---|---|---|---|---|
| M0 | Skeleton | D1 ~11:00 | Not started | — |
| M1 | First detection | D1 night | Not started | v0.1.0 |
| M2 | Full scan pipeline | D2 night | Not started | v0.2.0 |
| M3 | Feature complete | D3 night | Not started | v0.3.0 |
| M4 | Evaluated | D4 ~13:00 | Not started | v0.9.0 |
| M5 | Release | D4 night | Not started | v1.0.0 |

## Phases

State values: `Not started` → `In progress` → `Gate review` (agent believes gate passes; owner
verifying) → `Done` (owner approved) / `Blocked`.

| Phase | Name | State | Gate passed | Owner approved | Notes |
|---|---|---|---|---|---|
| 0 | Bootstrap | Not started | ☐ | ☐ | |
| 1 | Sandbox + first detection | Not started | ☐ | ☐ | |
| 2 | Trace parser | Not started | ☐ | ☐ | |
| 3 | Rules + verdict + use phase | Not started | ☐ | ☐ | |
| 4 | Compare | Not started | ☐ | ☐ | |
| 5 | Advisories + real packages | Not started | ☐ | ☐ | |
| 6 | Reports | Not started | ☐ | ☐ | |
| 7 | Evaluation | Not started | ☐ | ☐ | |
| 8 | Docs, demo, release | Not started | ☐ | ☐ | |

## Current phase checklist (copy from the phase file when a phase starts)

Phase 0 — see [`phases/PHASE-0-bootstrap.md`](phases/PHASE-0-bootstrap.md)

- [ ] P0.1 `pyproject.toml`, package skeleton, version 0.1.0.dev0
- [ ] P0.2 Directory skeleton per REPOSITORY-LAYOUT
- [ ] P0.3 CLI skeleton with all subcommands (stubs) + `--version`
- [ ] P0.4 `tests/conftest.py` with `--docker` option; smoke tests
- [ ] P0.5 ruff config; CI workflow
- [ ] P0.6 `scripts/setup.ps1`
- [ ] P0.7 README quick start check; STATUS / WORKLOG / CHANGELOG updated
- [ ] Gate: all Phase 0 tests and checks pass; evidence in WORKLOG

## Blockers

| Since | Blocker | Tried | Needs |
|---|---|---|---|
| — | — | — | — |

## Decisions needed from the owner

| # | Question | Default if no answer | Status |
|---|---|---|---|
| D1 | GitHub repo name/visibility | `packagescope`, private until submission | **Decided:** `irtaza-shahzad/packagescope`, private (25 Nov) |
| D2 | Workflow: branch per phase + owner merges, or commit directly to `main`? | Branch per phase | **Decided:** all changes via PRs; commit after each task's checks; owner merges with merge commits ([GIT-WORKFLOW](GIT-WORKFLOW.md)) (25 Nov) |
| D3 | License | MIT | **Decided:** no license file (25 Nov) |
| D4 | Include an "AI assistance disclosure" section in the docs/report? | Yes | **Decided:** no disclosure section (25 Nov) |
| D5 | If strace needs `seccomp=unconfined` on Docker Desktop, accept it for the sandbox only? | Ask at the time | **Decided:** accepted, sandbox container only, as the last fallback step; record in ADR-0001 (25 Nov) |

## Proposed scope changes (agents propose, owner decides)

| # | Proposal | Reason | Decision |
|---|---|---|---|
| — | — | — | — |

## Applied cuts

None yet. (Cut list: ROADMAP §5.)
