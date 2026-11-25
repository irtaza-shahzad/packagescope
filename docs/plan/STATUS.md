# Project Status — single source of truth

> **Agents:** read this first, update it last (AGENTS.md §9). Keep it short and current; history
> goes to [`WORKLOG.md`](WORKLOG.md).

| Field | Value |
|---|---|
| **Last updated** | 2026-11-26 01:10 (UTC+5) by Phase 5 review fix |
| **Repository** | <https://github.com/irtaza-shahzad/packagescope> (private; merge commits only) |
| **Current phase** | **Phase 5 — advisories + real packages** ([spec](phases/PHASE-5-advisories.md)) |
| **Phase state** | Gate review |
| **Current branch / PR** | `phase/5-advisories` / [PR #8](https://github.com/irtaza-shahzad/packagescope/pull/8) (ready for review) |
| **Latest tag** | `v0.2.0` (M2, on `main` at `fad8c46`) |
| **Days left to submission** | 3 (submission Sun 29 Nov) |
| **Next action** | Owner: review Phase 5 evidence in PR #8, run reviewer verification with scans one at a time, then merge with a merge commit. Agent: wait for approval before Phase 6. No tag at Phase 5 (M3 ends after Phase 6). |

## Milestones

| ID | Name | Target | Status | Tag |
|---|---|---|---|---|
| M0 | Skeleton | D1 ~11:00 | Done (PR #3 merged 25 Nov 10:06) | — |
| M1 | First detection | D1 night | Done (PR #4 merged 25 Nov) | v0.1.0 |
| M2 | Full scan pipeline | D2 night | Done (PR #6 merged 25 Nov) | v0.2.0 |
| M3 | Feature complete | D3 night | In progress | v0.3.0 |
| M4 | Evaluated | D4 ~13:00 | Not started | v0.9.0 |
| M5 | Release | D4 night | Not started | v1.0.0 |

## Phases

State values: `Not started` → `In progress` → `Gate review` (agent believes gate passes; owner
verifying) → `Done` (owner approved) / `Blocked`.

| Phase | Name | State | Gate passed | Owner approved | Notes |
|---|---|---|---|---|---|
| 0 | Bootstrap | Done | ☑ | ☑ | [PR #3](https://github.com/irtaza-shahzad/packagescope/pull/3) merged (owner approved in chat) |
| 1 | Sandbox + first detection | Done | ☑ | ☑ | [PR #4](https://github.com/irtaza-shahzad/packagescope/pull/4) merged (owner approved in chat); tag `v0.1.0` |
| 2 | Trace parser | Done | ☑ | ☑ | [PR #5](https://github.com/irtaza-shahzad/packagescope/pull/5) merged (owner approved in chat; no tag for this phase) |
| 3 | Rules + verdict + use phase | Done | ☑ | ☑ | [PR #6](https://github.com/irtaza-shahzad/packagescope/pull/6) merged (owner approved in chat); tag `v0.2.0` |
| 4 | Compare | Done | ☑ | ☑ | [PR #7](https://github.com/irtaza-shahzad/packagescope/pull/7) merged as `5352dc8` (owner approved in chat) |
| 5 | Advisories + real packages | Gate review | ☑ | ☐ | [PR #8](https://github.com/irtaza-shahzad/packagescope/pull/8) |
| 6 | Reports | Not started | ☐ | ☐ | |
| 7 | Evaluation | Not started | ☐ | ☐ | |
| 8 | Docs, demo, release | Not started | ☐ | ☐ | |

## Current phase checklist (copy from the phase file when a phase starts)

Phase 5 — see [`phases/PHASE-5-advisories.md`](phases/PHASE-5-advisories.md)

- [x] P5.1 Registry metadata check and script-disabled vendoring; SHA-256 locked tarballs
- [x] P5.2 Temporary lockfile-only npm audit recording with raw JSON and metadata
- [x] P5.3 Offline advisory summarizer with explicit unavailable reasons
- [x] P5.4 Recorded and synthetic audit fixtures
- [x] P5.5 `advisory` command and `prep` integration
- [x] P5.6 Four real catalog targets and two usage scripts
- [x] P5.7 Scan summaries and comparison advisory delta; behaviour verdict remains separate
- [x] P5.8 Doctor checks vendored hashes and usable advisory snapshots
- [ ] P5.9 `--fail-on-advisories` (Could; deferred because the required behaviour verdict and advisory display are complete)
- [x] P5.10 Docs, status, worklog and changelog
- [x] Gate: `pytest` 262 passed / 31 skipped; `pytest --docker tests/integration tests/e2e` 31 passed; full `pytest --docker` 293 passed on head `a18b0b2`. R1–R4 each complete with zero findings; lodash comparison verified. Host npm metadata and packing now run from a temporary preparation directory (owner review pending).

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
