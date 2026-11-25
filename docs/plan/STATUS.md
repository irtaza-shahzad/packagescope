# Project Status — single source of truth

> **Agents:** read this first, update it last (AGENTS.md §9). Keep it short and current; history
> goes to [`WORKLOG.md`](WORKLOG.md).

| Field | Value |
|---|---|
| **Last updated** | 2026-11-25 11:30 (UTC+5) by Phase 2 agent |
| **Repository** | <https://github.com/irtaza-shahzad/packagescope> (private; merge commits only) |
| **Current phase** | **Phase 2 — strace parsing and event model** ([spec](phases/PHASE-2-trace-parser.md)) |
| **Phase state** | Gate review |
| **Current branch / PR** | `phase/2-trace-parser` / [PR #5](https://github.com/irtaza-shahzad/packagescope/pull/5) (ready for review) |
| **Latest tag** | `v0.1.0` (M1, on `main` at `daf166e`) |
| **Days left to submission** | 4 (submission Sun 29 Nov) |
| **Next action** | Owner: run the Phase 2 reviewer verification and merge PR #5 (merge commit). Agent: then branch `phase/3-rules-verdict` from updated `main` and start P3.1 |

## Milestones

| ID | Name | Target | Status | Tag |
|---|---|---|---|---|
| M0 | Skeleton | D1 ~11:00 | Done (PR #3 merged 25 Nov 10:06) | — |
| M1 | First detection | D1 night | Done (PR #4 merged 25 Nov) | v0.1.0 |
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
| 1 | Sandbox + first detection | Done | ☑ | ☑ | [PR #4](https://github.com/irtaza-shahzad/packagescope/pull/4) merged (owner approved in chat); tag `v0.1.0` |
| 2 | Trace parser | Gate review | ☑ | ☐ | [PR #5](https://github.com/irtaza-shahzad/packagescope/pull/5) |
| 3 | Rules + verdict + use phase | Not started | ☐ | ☐ | |
| 4 | Compare | Not started | ☐ | ☐ | |
| 5 | Advisories + real packages | Not started | ☐ | ☐ | |
| 6 | Reports | Not started | ☐ | ☐ | |
| 7 | Evaluation | Not started | ☐ | ☐ | |
| 8 | Docs, demo, release | Not started | ☐ | ☐ | |

## Current phase checklist (copy from the phase file when a phase starts)

Phase 2 — see [`phases/PHASE-2-trace-parser.md`](phases/PHASE-2-trace-parser.md)

- [x] P2.1 Models (`SyscallRecord`, `ProcessInfo`, `Event`, `ParseStats`, `ObservedAction`)
- [x] P2.2 Line parser (unfinished/resumed, signals, exits, escapes, `-yy`, pid-less and garbled lines)
- [x] P2.3 Argument decoding (exec, open family, connect/sendto/sendmsg sockaddrs, clone/fork/vfork)
- [x] P2.4 Process tree (thread groups; spawn links survive vfork resume ordering)
- [x] P2.5 Event builder (`t_rel_s` from `phases.log`, ids, evidence)
- [x] P2.6 Normalizer + default policy file and loader (endpoint labels need it)
- [x] P2.7 Observed actions with noise filter
- [x] P2.8 Runner writes `events.jsonl` + `parse_stats.json`; `scan` prints counts per phase
- [x] P2.9 Docs (DATA-CONTRACTS §2/§3/§3a, ARCHITECTURE, DETECTION-RULES, phase file, WORKLOG, CHANGELOG)
- [x] Gate: `pytest` 150 passed / 17 skipped; `pytest --docker` (integration + e2e) 16 passed; coverage `packagescope.trace` 91-100 % per module (95 % with `analysis`); real scans of 1.0.0 / 1.1.0 write `events.jsonl` with the credentials event and 0 unparsed lines (owner verification pending)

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
