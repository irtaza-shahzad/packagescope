# Project Status — single source of truth

> **Agents:** read this first, update it last (AGENTS.md §9). Keep it short and current; history
> goes to [`WORKLOG.md`](WORKLOG.md).

| Field | Value |
|---|---|
| **Last updated** | 2026-11-25 10:50 (UTC+5) by Phase 1 agent |
| **Repository** | <https://github.com/irtaza-shahzad/packagescope> (private; merge commits only) |
| **Current phase** | **Phase 1 — Sandbox environment and first detection** ([spec](phases/PHASE-1-sandbox.md)) |
| **Phase state** | Gate review |
| **Current branch / PR** | `phase/1-sandbox` / [PR #4](https://github.com/irtaza-shahzad/packagescope/pull/4) (ready for review) |
| **Latest tag** | — (`v0.1.0` after PR #4 is merged) |
| **Days left to submission** | 4 (submission Sun 29 Nov) |
| **Next action** | Owner: run the Phase 1 reviewer verification (Docker Desktop running) and merge PR #4 (merge commit); then tag `v0.1.0` on `main`. Agent: branch `phase/2-trace-parser` from updated `main` and start P2.1 |

## Milestones

| ID | Name | Target | Status | Tag |
|---|---|---|---|---|
| M0 | Skeleton | D1 ~11:00 | Done (PR #3 merged 25 Nov 10:06) | — |
| M1 | First detection | D1 night | Gate review (PR #4) | v0.1.0 |
| M2 | Full scan pipeline | D2 night | Not started | v0.2.0 |
| M3 | Feature complete | D3 night | Not started | v0.3.0 |
| M4 | Evaluated | D4 ~13:00 | Not started | v0.9.0 |
| M5 | Release | D4 night | Not started | v1.0.0 |

## Phases

State values: `Not started` → `In progress` → `Gate review` (agent believes gate passes; owner
verifying) → `Done` (owner approved) / `Blocked`.

| Phase | Name | State | Gate passed | Owner approved | Notes |
|---|---|---|---|---|---|
| 0 | Bootstrap | Done | ☑ | ☑ | [PR #3](https://github.com/irtaza-shahzad/packagescope/pull/3) merged (owner approved in chat) |
| 1 | Sandbox + first detection | Gate review | ☑ | ☐ | [PR #4](https://github.com/irtaza-shahzad/packagescope/pull/4); no strace fallback needed |
| 2 | Trace parser | Not started | ☐ | ☐ | |
| 3 | Rules + verdict + use phase | Not started | ☐ | ☐ | |
| 4 | Compare | Not started | ☐ | ☐ | |
| 5 | Advisories + real packages | Not started | ☐ | ☐ | |
| 6 | Reports | Not started | ☐ | ☐ | |
| 7 | Evaluation | Not started | ☐ | ☐ | |
| 8 | Docs, demo, release | Not started | ☐ | ☐ | |

## Current phase checklist (copy from the phase file when a phase starts)

Phase 1 — see [`phases/PHASE-1-sandbox.md`](phases/PHASE-1-sandbox.md)

- [x] P1.1 Sandbox image, harness, collector
- [x] P1.2 Docker wrapper
- [x] P1.3 `env build|up|down|status`, `doctor`
- [x] P1.4 Controlled `datefmt-demo` 1.0.0 / 1.1.0, catalog, usage script
- [x] P1.5 Deterministic builder, `prep --targets-only`, lock file
- [x] P1.6 Runner + `scan` (install and use phases; prints INCONCLUSIVE, exit 3, until analysis exists)
- [x] P1.7 First-detection helper (test-only, `tests/support.py`)
- [x] P1.8 Real fixtures (traces, manifests, phases logs, collector sample)
- [x] P1.9 ADR-0001 verification log
- [x] P1.10 Docs (SANDBOX-SPEC, DATA-CONTRACTS, SAFETY-POLICY, THREAT-MODEL, RISKS, STATUS, WORKLOG, CHANGELOG)
- [x] Gate: all tests pass (`pytest` 87 passed / 16 skipped; `pytest --docker` 102 passed / 1 skipped); benign install has 0 AF_INET connects; strace works without fallback; fixtures + ADR log committed (owner verification pending)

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
