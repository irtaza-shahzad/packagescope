# Project Status — single source of truth

> **Agents:** read this first, update it last (AGENTS.md §9). Keep it short and current; history
> goes to [`WORKLOG.md`](WORKLOG.md).

| Field | Value |
|---|---|
| **Last updated** | 2026-11-25 13:10 (UTC+5) by Phase 3 agent |
| **Repository** | <https://github.com/irtaza-shahzad/packagescope> (private; merge commits only) |
| **Current phase** | **Phase 3 — use phase, rules, completeness and verdict** ([spec](phases/PHASE-3-rules.md)) |
| **Phase state** | Gate review |
| **Current branch / PR** | `phase/3-rules` / [PR #6](https://github.com/irtaza-shahzad/packagescope/pull/6) (ready for review) |
| **Latest tag** | `v0.1.0` (M1, on `main` at `daf166e`) |
| **Days left to submission** | 4 (submission Sun 29 Nov) |
| **Next action** | Owner: run `packagescope env build` (collector changed), then the Phase 3 reviewer verification, and merge PR #6 (merge commit); tag `v0.2.0`. Agent: then branch `phase/4-compare` from updated `main` and start P4.1 |

## Milestones

| ID | Name | Target | Status | Tag |
|---|---|---|---|---|
| M0 | Skeleton | D1 ~11:00 | Done (PR #3 merged 25 Nov 10:06) | — |
| M1 | First detection | D1 night | Done (PR #4 merged 25 Nov) | v0.1.0 |
| M2 | Full scan pipeline | D2 night | Gate review (PR #6) | v0.2.0 |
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
| 3 | Rules + verdict + use phase | Gate review | ☑ | ☐ | [PR #6](https://github.com/irtaza-shahzad/packagescope/pull/6) |
| 4 | Compare | Not started | ☐ | ☐ | |
| 5 | Advisories + real packages | Not started | ☐ | ☐ | |
| 6 | Reports | Not started | ☐ | ☐ | |
| 7 | Evaluation | Not started | ☐ | ☐ | |
| 8 | Docs, demo, release | Not started | ☐ | ☐ | |

## Current phase checklist (copy from the phase file when a phase starts)

Phase 3 — see [`phases/PHASE-3-rules.md`](phases/PHASE-3-rules.md)

- [x] P3.1 Use phase (harness and runner options existed since Phase 1; verified on 1.2.0/1.3.0; CR stripped from the stdin canary)
- [x] P3.2 `datefmt-demo` 1.2.0 (use-time payload) and 1.3.0 (hangs); `failure-crash.js`; catalog + lock
- [x] P3.3 Host watchdog + guaranteed cleanup (unit test with a fake client; integration tests after S4 and a real watchdog kill)
- [x] P3.4 Policy + `--policy` + manifest hash (done in Phase 2)
- [x] P3.5 Delivery analysis (`analysis/delivery.py`); collector creates an empty log at startup
- [x] P3.6 Rules PS-R1..PS-R5, deduplication, finding IDs
- [x] P3.7 Phase status, completeness, verdict, exit codes, texts
- [x] P3.8 `report.json` (DATA-CONTRACTS §7; advisory placeholder until Phase 5)
- [x] P3.9 CLI `scan` summary / `--runs` consistency / `-q`, `list`, spec validation
- [x] P3.10 Calibration: 1.0.0 x4 -> 0 findings; `/etc/svc.conf`, `/etc/netsvc.conf` added to noise
- [x] P3.11 Fixtures: 1.2.0 use trace + collector log; `report.json` for S1, S2, S3, S4, S4b
- [x] P3.12 Docs (DETECTION-RULES, DATA-CONTRACTS, SANDBOX-SPEC, CLI-SPEC, phase file, WORKLOG, CHANGELOG)
- [x] Gate: `pytest` 213 passed / 24 skipped; `pytest --docker` 236 passed / 1 skipped; S1-S4 and S4b correct; `scan --runs 3 datefmt-demo@1.1.0` consistent (owner verification pending)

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
