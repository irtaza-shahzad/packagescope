# Project Status — single source of truth

> **Agents:** read this first, update it last (AGENTS.md §9). Keep it short and current; history
> goes to [`WORKLOG.md`](WORKLOG.md).

| Field | Value |
|---|---|
| **Last updated** | 2026-11-25 23:55 (UTC+5) by Phase 4 agent |
| **Repository** | <https://github.com/irtaza-shahzad/packagescope> (private; merge commits only) |
| **Current phase** | **Phase 4 — version comparison** ([spec](phases/PHASE-4-compare.md)) |
| **Phase state** | Gate review |
| **Current branch / PR** | `phase/4-compare` / [PR #7](https://github.com/irtaza-shahzad/packagescope/pull/7) (ready for review) |
| **Latest tag** | `v0.2.0` (M2, on `main` at `fad8c46`) |
| **Days left to submission** | 4 (submission Sun 29 Nov) |
| **Next action** | Owner: run the Phase 4 reviewer verification (one scan or compare at a time; concurrent scans are now refused) and merge PR #7 (merge commit). Agent: then branch `phase/5-advisories` from updated `main` and start P5.1 |

## Milestones

| ID | Name | Target | Status | Tag |
|---|---|---|---|---|
| M0 | Skeleton | D1 ~11:00 | Done (PR #3 merged 25 Nov 10:06) | — |
| M1 | First detection | D1 night | Done (PR #4 merged 25 Nov) | v0.1.0 |
| M2 | Full scan pipeline | D2 night | Done (PR #6 merged 25 Nov) | v0.2.0 |
| M3 | Feature complete | D3 night | Not started | v0.3.0 |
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
| 4 | Compare | Gate review | ☑ | ☐ | [PR #7](https://github.com/irtaza-shahzad/packagescope/pull/7) |
| 5 | Advisories + real packages | Not started | ☐ | ☐ | |
| 6 | Reports | Not started | ☐ | ☐ | |
| 7 | Evaluation | Not started | ☐ | ☐ | |
| 8 | Docs, demo, release | Not started | ☐ | ☐ | |

## Current phase checklist (copy from the phase file when a phase starts)

Phase 4 — see [`phases/PHASE-4-compare.md`](phases/PHASE-4-compare.md)

- [x] P4.1 `analysis/compare.py`: signature -> phase sets; `added`, `removed`, `phase_changed`, `not_observed_incomplete`, `unchanged_count`
- [x] P4.2 Findings delta by `(rule_id, phase, target)` (+ `not_observed_incomplete`) and verdict change
- [x] P4.3 Comparison status/reasons (`old:`/`new:` prefixes), `policy_mismatch` warning, exit codes
- [x] P4.4 Headline generator (grammar in DATA-CONTRACTS §8)
- [x] P4.5 CLI `compare` (fresh scans or `--old-run/--new-run`), console summary, `-q` line, `comparison.json`
- [x] P4.6 Advisory delta field (keys ready; real data in Phase 5)
- [x] P4.7 Lifecycle-script diff read from the tarball with `tarfile` (never extracted or run)
- [x] P4.8 Fixtures C1, C2, C3, self-compare; S1-S4b reports refreshed with the calibrated policy
- [x] P4.9 Docs; network guard against concurrent scans (R-19, T-P4-12)
- [x] Gate: `pytest` 244 passed / 28 skipped; `pytest --docker` 271 passed / 1 skipped; C1/C2/C3/self verified on real scans (owner verification pending)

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
