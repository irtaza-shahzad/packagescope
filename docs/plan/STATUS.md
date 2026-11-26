# Project Status — single source of truth

> **Agents:** read this first, update it last (AGENTS.md §9). Keep it short and current; history
> goes to [`WORKLOG.md`](WORKLOG.md).

| Field | Value |
|---|---|
| **Last updated** | 2026-11-26 15:52 (UTC+5) by Phase 6 agent |
| **Repository** | <https://github.com/irtaza-shahzad/packagescope> (private; merge commits only) |
| **Current phase** | **Phase 6 — reports** ([spec](phases/PHASE-6-reports.md)) |
| **Phase state** | In progress |
| **Current branch / PR** | `phase/6-reports` / [draft PR #9](https://github.com/irtaza-shahzad/packagescope/pull/9) |
| **Latest tag** | `v0.2.0` (M2, on `main` at `fad8c46`) |
| **Days left to submission** | 3 (submission Sun 29 Nov) |
| **Next action** | Owner: review [PR #9](https://github.com/irtaza-shahzad/packagescope/pull/9) and open the S2, S4 and C1 fallback HTML reports. Confirm verdict, riskiest finding and evidence are found quickly, then approve/merge with a merge commit. Agent will tag M3 afterward. |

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
| 5 | Advisories + real packages | Done | ☑ | ☑ | [PR #8](https://github.com/irtaza-shahzad/packagescope/pull/8) merged as `10910c5` (owner approved in chat) |
| 6 | Reports | Gate review | ☐ | ☐ | [PR #9](https://github.com/irtaza-shahzad/packagescope/pull/9); tests pass, owner visual review pending |
| 7 | Evaluation | Not started | ☐ | ☐ | |
| 8 | Docs, demo, release | Not started | ☐ | ☐ | |

## Current phase checklist (copy from the phase file when a phase starts)

Phase 6 — see [`phases/PHASE-6-reports.md`](phases/PHASE-6-reports.md)

- [x] P6.1 Finalize JSON builders, deterministic ordering, schemas and tests
- [x] P6.2 Markdown scan rendering and escaping
- [x] P6.3 Standalone HTML scan rendering and escaping
- [x] P6.4 Comparison rendering in Markdown and HTML
- [x] P6.5 `packagescope report <dir>` offline re-render command
- [x] P6.6 Console output polish and report links
- [x] P6.7 Fallback sample outputs for S1–S4 and C1–C3
- [x] P6.8 Docs, status, worklog and changelog
- [ ] Gate: full tests passed; owner visual review pending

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
