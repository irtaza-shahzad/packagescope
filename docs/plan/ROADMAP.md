# Roadmap — 4-Day Build Plan

Build window: **Wed 25 Nov → Sat 28 Nov 2026**. **Sun 29 Nov = buffer + submission only** (no new
features). Evaluation/demo: 30 Nov onwards.

The order follows the proposal's development approach: *isolated environment + one known
file-access detection → use-phase monitoring, rules, version comparison → vulnerability report →
test selected examples → documentation*, with "a reliable core over interface styling or
additional package support".

## 1. Phases at a glance

| Phase | Name | Day | Est. effort | Depends on | Milestone at exit |
|---|---|---|---|---|---|
| [0](phases/PHASE-0-bootstrap.md) | Repository bootstrap and tooling | D1 Wed (AM) | 1.5 h | — | M0 Skeleton |
| [1](phases/PHASE-1-sandbox.md) | Sandbox environment and first detection | D1 Wed (PM) | 5 h | 0 | **M1 First detection** (`v0.1.0`) |
| [2](phases/PHASE-2-trace-parser.md) | strace parsing and event model | D2 Thu (AM) | 4 h | 1 (real traces) | — |
| [3](phases/PHASE-3-rules.md) | Use-phase monitoring, rules, verdict | D2 Thu (PM) | 5 h | 2 | **M2 Full scan pipeline** (`v0.2.0`) |
| [4](phases/PHASE-4-compare.md) | Version comparison | D3 Fri (AM) | 3 h | 3 | — |
| [5](phases/PHASE-5-advisories.md) | Advisory (npm audit) integration and real packages | D3 Fri (midday) | 3 h | 0 (summary), 3 (scan integration) | — |
| [6](phases/PHASE-6-reports.md) | Reports (JSON, Markdown, HTML) | D3 Fri (PM) | 4 h | 3, 4, 5 | **M3 Feature complete** (`v0.3.0`) |
| [7](phases/PHASE-7-evaluation.md) | Evaluation harness and metrics | D4 Sat (AM) | 4 h | 6 | **M4 Evaluated** (`v0.9.0`) |
| [8](phases/PHASE-8-release.md) | Documentation, demo hardening, release | D4 Sat (PM) | 5 h | 7 | **M5 Release** (`v1.0.0`) |
| — | Buffer, final checks, submit | D5 Sun | — | 8 | Submitted |

Effort assumes AI agents write the code and the owner reviews. Owner review time per gate:
~20–30 min. Budget it.

## 2. Dependency graph and parallel work

```mermaid
flowchart LR
  P0[P0 Bootstrap] --> P1[P1 Sandbox + first detection]
  P1 --> P2[P2 Trace parser]
  P2 --> P3[P3 Rules + verdict + use phase]
  P3 --> P4[P4 Compare]
  P0 --> P5a[P5a Advisory summarizer<br/>pure Python, fixtures]
  P3 --> P5b[P5b Real packages in sandbox]
  P5a --> P5b
  P4 --> P6[P6 Reports]
  P5b --> P6
  P6 --> P7[P7 Evaluation]
  P7 --> P8[P8 Docs, demo, release]
```

Parallelization opportunities (if the owner runs a second agent):
- **P5a** (advisory summarizer + `prep` vendor/advisories commands, using recorded fixtures) is
  pure Python and can start on **D2** in parallel with P2/P3. Use a separate branch
  `phase/5-advisories`.
- Markdown renderer skeleton (P6) can start once DATA-CONTRACTS §7 is stable (D2 evening), using
  fixture `report.json` files.
- Docs (`guides/SETUP.md`) can be drafted during P7 runs (evaluation runs take wall-clock time).

## 3. Day-by-day plan

### Day 1 — Wed 25 Nov: environment and first detection
| Block | Work | Exit check |
|---|---|---|
| Morning | Owner: create GitHub repo, push docs. Agent: Phase 0 | `pytest`, `ruff`, `packagescope --version` pass |
| Afternoon | Phase 1: Dockerfile, harness, collector, `env`/`doctor`, controlled 1.0.0 + 1.1.0, install-phase run | Image builds; isolation tests pass |
| Evening | Phase 1 gate: first detection (1.1.0 install trace shows credentials read; 1.0.0 doesn't); save real trace fixtures; ADR-0001 verification log | **M1**, tag `v0.1.0` |

### Day 2 — Thu 26 Nov: parsing, rules, full scan
| Block | Work | Exit check |
|---|---|---|
| Morning | Phase 2: parser, process tree, events, normalization | Parser tests + real fixtures < 1% unparsed |
| Afternoon | Phase 3: use phase, 1.2.0 + 1.3.0, policy, rules, delivery, verdict, minimal report.json + console | Rule and verdict unit tests |
| Evening | Phase 3 gate: S1–S4 e2e pass. *(Optional parallel: P5a advisory summarizer)* | **M2**, tag `v0.2.0` |

### Day 3 — Fri 27 Nov: comparison, advisories, reports
| Block | Work | Exit check |
|---|---|---|
| Morning | Phase 4: compare engine + CLI; C1–C3 + self-compare | e2e comparisons pass |
| Midday | Phase 5: vendor lodash/minimist, record advisories, summarizer, UNAVAILABLE states, real-package scans | Audit accuracy tests; R1–R4 no findings |
| Afternoon/Evening | Phase 6: report builder, Markdown, HTML, schemas, escaping tests | **M3**, tag `v0.3.0` |

### Day 4 — Sat 28 Nov: evaluate, document, release
| Block | Work | Exit check |
|---|---|---|
| Morning | Phase 7: evaluation runner + metrics; full run with 5 repeats; commit `evaluation/results/final/` | Targets met or honestly documented. **M4**, `v0.9.0` |
| Afternoon | Phase 8: SETUP/USAGE guides, as-built architecture, SECURITY-ANALYSIS with real numbers, demo script, fallback outputs | Docs complete |
| Evening | Fresh-clone rehearsal ×2 (one offline), CHANGELOG, tag | **M5**, tag `v1.0.0` |

### Day 5 — Sun 29 Nov: buffer and submission
Fix only release-blocking bugs (each fix needs a test). Build submission archive, upload to Google
Classroom, fill the course Google Sheet. See [`../deliverables/SUBMISSION-CHECKLIST.md`](../deliverables/SUBMISSION-CHECKLIST.md).

## 4. Milestones

| ID | Name | Target | Definition | Tag |
|---|---|---|---|---|
| M0 | Skeleton | D1 ~11:00 | Phase 0 gate passed | — |
| M1 | First detection | D1 night | Isolated sandbox works; a known file-access action is detected in 1.1.0 and absent in 1.0.0 | `v0.1.0` |
| M2 | Full scan pipeline | D2 night | `scan` runs install + use, rules + verdict; S1–S4 correct | `v0.2.0` |
| M3 | Feature complete | D3 night | compare + advisories + all report formats | `v0.3.0` |
| M4 | Evaluated | D4 ~13:00 | Evaluation committed with metrics | `v0.9.0` |
| M5 | Release | D4 night | Docs, demo, rehearsals, checklist complete | `v1.0.0` |

## 5. Schedule control and cut list

Checkpoint triggers (owner checks at each):

| Checkpoint | If not reached | Action |
|---|---|---|
| M1 by **D2 10:00** | Sandbox/strace blocked | Apply SANDBOX-SPEC §3 fallback immediately; skip Phase 1 nice-to-haves; `seccomp=unconfined` is pre-approved as the last step (STATUS D5) |
| M2 by **D3 09:00** | Rules/verdict late | Apply cuts 1–3 (below); start P5a in parallel |
| M3 by **D4 09:00** | Reports late | Apply cuts 4–7; HTML dropped first among report items |
| M4 by **D4 16:00** | Evaluation late | Cut 8 (3 repeats); run evaluation overnight-free subset (S1–S4, C1–C2 first) |
| M5 by **D5 12:00** | Docs late | Submit with what is done; never submit with failing tests on `main` |

Cut list (apply strictly in order; full rationale in [`../product/SCOPE.md`](../product/SCOPE.md) §5):
1. `scan --phases` option
2. Lifecycle-script static diff in comparisons
3. PS-R5 exfiltration-chain rule
4. Docker tests in GitHub Actions
5. `minimist` package
6. JSON Schema files/validation (keep structural tests)
7. HTML report (keep Markdown)
8. Repeats 5 → 3

Never cut: see SCOPE §5 "Never cut".

## 6. Versioning

Every phase is delivered as one pull request from `phase/<n>-<slug>` into `main`, built from
task-sized commits that each passed their checks; the owner merges with a merge commit
([`GIT-WORKFLOW.md`](GIT-WORKFLOW.md)). SemVer tags on `main` after the owner merges the
milestone's PR. `__version__` in
`src/packagescope/__init__.py` and `pyproject.toml` must match the tag. CHANGELOG sections are
created at each tag.
