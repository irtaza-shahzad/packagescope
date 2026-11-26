# Project Status — single source of truth

> **Agents:** read this first, update it last (AGENTS.md §9). Keep it short and current; history
> goes to [`WORKLOG.md`](WORKLOG.md).

| Field | Value |
|---|---|
| **Last updated** | 2026-11-26 17:06 (UTC+5) by Phase 7 agent |
| **Repository** | <https://github.com/irtaza-shahzad/packagescope> (private; merge commits only) |
| **Current phase** | **Phase 7 — evaluation** ([spec](phases/PHASE-7-evaluation.md)) |
| **Phase state** | Gate review |
| **Current branch / PR** | `phase/7-evaluation` / [PR #11](https://github.com/irtaza-shahzad/packagescope/pull/11) |
| **Latest tag** | `v0.3.0` (M3, on `main` at `085d732`) |
| **Days left to submission** | 3 (submission Sun 29 Nov) |
| **Next action** | Owner: review [Phase 7 PR #11](https://github.com/irtaza-shahzad/packagescope/pull/11), run its reviewer verification, and merge with a merge commit if approved. [Fix PR #10](https://github.com/irtaza-shahzad/packagescope/pull/10) is green and awaits the owner's merge decision; merge it first to keep `main` green on Windows. After the Phase 7 merge, tag `v0.9.0` on `main`, then start Phase 8. |

## Milestones

| ID | Name | Target | Status | Tag |
|---|---|---|---|---|
| M0 | Skeleton | D1 ~11:00 | Done (PR #3 merged 25 Nov 10:06) | — |
| M1 | First detection | D1 night | Done (PR #4 merged 25 Nov) | v0.1.0 |
| M2 | Full scan pipeline | D2 night | Done (PR #6 merged 25 Nov) | v0.2.0 |
| M3 | Feature complete | D3 night | Done (PR #9 merged 26 Nov) | v0.3.0 |
| M4 | Evaluated | D4 ~13:00 | Gate review (PR #11) | v0.9.0 |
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
| 5 | Advisories + real packages | Done | ☑ | ☑ | [PR #8](https://github.com/irtaza-shahzad/packagescope/pull/8) merged as `10910c5` (owner approved in chat) |
| 6 | Reports | Done | ☑ | ☑ | [PR #9](https://github.com/irtaza-shahzad/packagescope/pull/9) merged as `085d732` (owner authorized in chat); tag `v0.3.0` |
| 7 | Evaluation | Gate review | ☑ | ☐ | [PR #11](https://github.com/irtaza-shahzad/packagescope/pull/11): ten target checks met, full Docker gate passed |
| 8 | Docs, demo, release | Not started | ☐ | ☐ | |

## Current phase checklist (copy from the phase file when a phase starts)

Phase 7 — see [`phases/PHASE-7-evaluation.md`](phases/PHASE-7-evaluation.md)

- [x] P7.1 Freeze scenarios and ground truth before the first evaluation run
- [x] P7.2 Scenario runner with repeated scans and comparison reuse
- [x] P7.3 Detection, false-alarm, consistency, timing, audit and network metrics
- [x] P7.4 `metrics.json`, `summary.md`, `runs.csv` outputs
- [x] P7.5 Full five-repeat evaluation and committed final results
- [x] P7.6 Investigate misses without changing ground truth (no misses)
- [x] P7.7 Refresh demo fallback from final runs
- [x] P7.8 Fill Security Analysis from committed metrics
- [x] P7.9 Docs, status, worklog and changelog
- [x] Gate: tests, targets or honest misses, final results and analysis

## Blockers

| Since | Blocker | Tried | Needs |
|---|---|---|---|
| 2026-11-26 | Windows checkout of fallback HTML breaks byte-identical re-rendering on `main` | Added LF rule and regression test; Level A and full Docker suite pass on [PR #10](https://github.com/irtaza-shahzad/packagescope/pull/10) | Owner merge decision; Phase 7 branch contains the fix |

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
