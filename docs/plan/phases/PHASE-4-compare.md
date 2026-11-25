# Phase 4 — Version Comparison

| Field | Value |
|---|---|
| Milestone at exit | — (feeds M3) |
| Day / effort | D3 Fri morning, ~3 h |
| Branch | `phase/4-compare` |
| Depends on | Phase 3 (scan reports + fixtures) |

## Goal

Proposal objective "Compare versions. Highlight newly observed actions and changes in when those
actions occur." Implement `packagescope compare` producing `comparison.json` (Markdown/HTML in
Phase 6), with the headline demos C1 and C2 working end to end.

## Read before starting

`DATA-CONTRACTS.md` §4, §8, `DETECTION-RULES.md` §7, ADR-0007, `CLI-SPEC.md` (`compare`),
`TARGET-PACKAGES.md` §4.

## Tasks

- [x] **P4.1** `analysis/compare.py`: load two scan results; map signature → phase set (+ rule ids,
  first times) for each; compute `added`, `removed`, `phase_changed`, `not_observed_incomplete`,
  `unchanged_count`.
- [x] **P4.2** Findings delta (`new`/`resolved`/`persisting` by `(rule_id, phase, target)`) and
  verdict change.
- [x] **P4.3** Comparison status and reasons (FR-CMP-04); exit code rules (DATA-CONTRACTS §8).
- [x] **P4.4** Headline generator (FR-CMP-06). Examples:
  - C1: "1.1.0 introduces 6 new install-time actions, including 3 high-severity findings."
  - C2: "1.2.0 introduces 6 new use-time actions; installation behaviour is unchanged."
  - C3: "6 actions moved from installation to use."
  - Self-compare: "No differences in observed actions."
  - *As built* (grammar in DATA-CONTRACTS §8): C2 reports **5** use-time actions plus "including
    3 high-severity findings", and C3 reads "5 actions moved from installation to use; 1 action
    no longer observed". The sixth C1 action is the lifecycle `/usr/bin/sh` exec (the postinstall runner, allowed at install time) that only exists at
    install time, so it is removed rather than moved. All ground-truth signatures are covered.
- [x] **P4.5** CLI `compare` (runs both scans or reuses `--old-run/--new-run`), output dir
  `runs/compare-<ts>-<name>-<old>-to-<new>/`, console summary; writes `comparison.json`.
- [x] **P4.6** Advisory delta field present (filled with real data in Phase 5).
- [x] **P4.7** *(Could)* lifecycle-script diff from `package.json` inside each tarball (read with
  `tarfile` on the host, **never executed**).
- [x] **P4.8** Save `comparison.json` fixtures for C1–C3 into `tests/fixtures/reports/`.
- [x] **P4.9** Docs/STATUS/WORKLOG/CHANGELOG.

## Required tests

| ID | Level | File | Asserts |
|---|---|---|---|
| T-P4-01 | unit | `tests/unit/test_compare.py` | Synthetic old/new: new signature → `added` with phases |
| T-P4-02 | unit | `test_compare.py` | Same signature install → use → `phase_changed` (not added/removed) |
| T-P4-03 | unit | `test_compare.py` | Old-only signature → `removed` when new run complete |
| T-P4-04 | unit | `test_compare.py` | New run incomplete → status `inconclusive`; old-only actions in `not_observed_incomplete`, not `removed`; exit 3 if no new findings |
| T-P4-05 | e2e | `tests/e2e/test_comparisons.py::test_c1` | C1: `added` ⊇ C1 ground truth signatures (all install phase); verdict change NO_VIOLATIONS_OBSERVED → REVIEW_REQUIRED; exit 1 |
| T-P4-06 | e2e | `test_c2` | C2: added signatures all in **use** phase; `findings_delta.new` has no install-phase findings |
| T-P4-07 | e2e | `test_c3` | C3: ground-truth signatures in `phase_changed` (install → use); none of them in added/removed |
| T-P4-08 | e2e | `test_self_compare` | 1.0.0 vs 1.0.0: no added/removed/phase_changed; exit 0 (consistency of compare) |
| T-P4-09 | unit | `test_compare_cli.py` | `--old-run/--new-run` with fixture dirs works without Docker; mismatched package names → exit 2 |
| T-P4-10 | unit | `test_compare.py` | Headline text for C1/C2/C3/self fixtures |
| T-P4-11 | unit | `test_lifecycle_diff.py` | *(Could)* 1.0.0 → 1.1.0 reports `postinstall` added |
| T-P4-12 | unit | `test_network_guard.py` | A scan refuses to start while another container is on `packagescope-net`, and aborts (removing its collector, never running the sandbox) if one joins after its collector starts |

## Exit gate

1. All tests pass; ruff clean.
2. C1, C2, C3 and self-compare behave as specified.
3. Owner verification below.

**Delivery (all phases):** every task was committed after its checks ([GIT-WORKFLOW](../GIT-WORKFLOW.md) §2) and pushed to `phase/4-compare`; the PR `phase/4-compare` -> `main` is marked ready with the template filled and Level C outputs pasted; the phase is Done only after the owner merges it (merge commit).

## Reviewer verification (owner)

```powershell
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.1.0; $LASTEXITCODE   # headline: new install-time actions; 1
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.2.0                  # install unchanged, use-time actions added
packagescope compare datefmt-demo@1.1.0 datefmt-demo@1.2.0                  # actions moved install -> use
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.0.0; $LASTEXITCODE   # no differences; 0
```

## Out of scope

Rendering comparison to MD/HTML (Phase 6); advisory delta content (Phase 5).
