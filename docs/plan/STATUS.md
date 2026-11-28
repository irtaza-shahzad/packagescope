# Project Status — single source of truth

> **Agents:** read this first, update it last (AGENTS.md §9). Keep it short and current; history
> goes to [`WORKLOG.md`](WORKLOG.md).

| Field | Value |
|---|---|
| **Last updated** | 2026-11-28 20:06 (UTC+5) by Phase 8 agent |
| **Repository** | <https://github.com/irtaza-shahzad/packagescope> (private; merge commits only) |
| **Current phase** | **Phase 8 — documentation, demo and release** ([spec](phases/PHASE-8-release.md)) |
| **Phase state** | In progress |
| **Current branch / PR** | `phase/8-release` / [draft PR #12](https://github.com/irtaza-shahzad/packagescope/pull/12) |
| **Latest tag** | `v0.9.0` (M4, on `main` at `353699f`) |
| **Days left to submission** | 1 (submission Sun 29 Nov) |
| **Next action** | Agent: obtain the Edge report screenshot and coordinate a real Wi-Fi-off rehearsal. Docker-stopped fallback, live demo (169.14 s), preflight (22.34 s), Level C, numbers integrity, online fresh clone and candidate archive checks passed. Owner fresh-clone review and submission remain. |

## Milestones

| ID | Name | Target | Status | Tag |
|---|---|---|---|---|
| M0 | Skeleton | D1 ~11:00 | Done (PR #3 merged 25 Nov 10:06) | — |
| M1 | First detection | D1 night | Done (PR #4 merged 25 Nov) | v0.1.0 |
| M2 | Full scan pipeline | D2 night | Done (PR #6 merged 25 Nov) | v0.2.0 |
| M3 | Feature complete | D3 night | Done (PR #9 merged 26 Nov) | v0.3.0 |
| M4 | Evaluated | D4 ~13:00 | Done (PR #11 merged 27 Nov) | v0.9.0 |
| M5 | Release | D4 night | In progress | v1.0.0 |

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
| 7 | Evaluation | Done | ☑ | ☑ | [PR #11](https://github.com/irtaza-shahzad/packagescope/pull/11) merged as `353699f` (owner authorized in chat); tag `v0.9.0` |
| 8 | Docs, demo, release | In progress | ☐ | ☐ | `phase/8-release` |

## Current phase checklist (copy from the phase file when a phase starts)

Phase 8 — see [`phases/PHASE-8-release.md`](phases/PHASE-8-release.md)

- [x] P8.1 Setup guide
- [ ] P8.2 Usage guide
- [x] P8.3 As-built architecture
- [x] P8.4 Security Analysis discussion
- [x] P8.5 PowerShell demo helper
- [x] P8.6 Fallback refresh
- [ ] P8.7 Fresh-clone and offline rehearsals
- [ ] P8.8 Release hygiene
- [ ] P8.9 Traceability statuses
- [ ] P8.10 Submission package
- [ ] P8.11 Final status, worklog and tag after owner approval
- [ ] Gate: release tests, rehearsals, docs and submission checks

## Blockers

| Since | Blocker | Tried | Needs |
|---|---|---|---|
| 27 Nov | Annotated report screenshot for P8.2 could not be captured through Computer Use | S2 report opened and verified in Edge; Windows Graphics Capture timed out twice, and Edge capture-toolbar input timed out | Owner may save Edge's full-page screenshot for annotation; keep P8.2/P8.8 open until image is committed |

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
