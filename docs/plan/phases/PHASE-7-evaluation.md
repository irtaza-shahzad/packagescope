# Phase 7 — Evaluation Harness and Metrics

| Field | Value |
|---|---|
| Milestone at exit | **M4 Evaluated** → tag `v0.9.0` |
| Day / effort | D4 Sat morning, ~4 h (includes ~30–45 min of wall-clock evaluation runs) |
| Branch | `phase/7-evaluation` |
| Depends on | Phase 6 |

## Goal

Measure what the proposal promised — "detection of the introduced actions, false alarms, analysis
time and consistency across repeated tests", plus audit-summary accuracy and separate reporting of
attempts vs deliveries — and commit the results that the security analysis will cite.

## Read before starting

`docs/testing/EVALUATION-PLAN.md` (all), `DATA-CONTRACTS.md` §10, `CLI-SPEC.md` (`evaluate`),
AGENTS.md rule 7 (integrity).

## Tasks

- [x] **P7.1** `evaluation/scenarios.json` (DATA-CONTRACTS §10) and `evaluation/ground_truth.json`
  (EVALUATION-PLAN §3) committed **before** the first evaluation run; record their SHA-256 in
  WORKLOG.
- [x] **P7.2** `evaluation/runner.py`: run each scenario N times (scenario-level overrides such as
  `use_timeout_s` for S4), collect report paths, timing, verdicts.
- [x] **P7.3** `evaluation/metrics.py`: detection, false alarms, unexpected findings, incomplete
  handling, consistency, timing stats, audit accuracy, attempt-vs-delivery table (EVALUATION-PLAN §4).
- [x] **P7.4** Outputs: `metrics.json`, `summary.md` (tables in EVALUATION-PLAN §6), `runs.csv`
  (one row per run: scenario, repeat, verdict, completeness, findings, signature hash, timings).
- [x] **P7.5** Full run: `packagescope evaluate --runs 5`. Copy the accepted result directory to
  `evaluation/results/final/` and commit it (include the per-scenario `report.json` files; raw
  traces optional if large — keep at least one S2 and S3 raw trace).
- [x] **P7.6** If a target is missed: investigate, fix the **tool** (not the ground truth), re-run;
  if still missed, document honestly in `SECURITY-ANALYSIS.md` §5 and STATUS.
  No target was missed in the frozen five-repeat evaluation; no correction was needed.
- [x] **P7.7** Refresh `docs/demo/fallback/` from the final run.
- [ ] **P7.8** Fill the results sections of `docs/security/SECURITY-ANALYSIS.md` from
  `metrics.json` (numbers copied exactly, with the file path cited).
- [ ] **P7.9** Docs/STATUS/WORKLOG/CHANGELOG.

## Required tests

| ID | Level | File | Asserts |
|---|---|---|---|
| T-P7-01 | unit | `tests/unit/test_metrics.py` | Detection rate computed from synthetic observed vs expected findings (match on rule_id + phase + target); optional expectations (PS-R5) don't count against detection when the rule is cut |
| T-P7-02 | unit | `test_metrics.py` | False alarms = findings in benign scenarios; unexpected = findings not in ground truth for malicious scenarios |
| T-P7-03 | unit | `test_metrics.py` | Consistency: identical signature sets → consistent; one differing run → inconsistent with `distinct_signature_sets = 2` |
| T-P7-04 | unit | `test_metrics.py` | Incomplete handling: S4/S4b must be `INCONCLUSIVE` in every run; any `NO_VIOLATIONS_OBSERVED` counts as a failure |
| T-P7-05 | unit | `test_metrics.py` | Timing stats (mean, median, min, max, stdev) correct, stdev 0 for one run |
| T-P7-06 | e2e | `tests/e2e/test_evaluate_smoke.py` | `evaluate --runs 1 --scenarios S1,S2` produces `metrics.json`, `summary.md`, `runs.csv` with expected keys |
| T-P7-07 | unit | `test_metrics.py` | Audit accuracy: each R-scenario's summary counts equal the raw file's metadata |
| T-P7-08 | unit | `test_evaluation_integrity.py` | Running the evaluator (mocked runs) leaves `scenarios.json` and `ground_truth.json` byte-identical |

## Exit gate

1. All tests pass; ruff clean.
2. `evaluation/results/final/` committed with `metrics.json`, `summary.md`, `runs.csv`.
3. Targets in EVALUATION-PLAN §5 met — or each miss explained in SECURITY-ANALYSIS with evidence.
4. SECURITY-ANALYSIS results sections filled with numbers that match `metrics.json`.

**Delivery (all phases):** every task was committed after its checks ([GIT-WORKFLOW](../GIT-WORKFLOW.md) §2) and pushed to `phase/7-evaluation`; the PR `phase/7-evaluation` -> `main` is marked ready with the template filled and Level C outputs pasted; the phase is Done only after the owner merges it (merge commit) and the milestone tag is pushed.

## Reviewer verification (owner)

```powershell
packagescope evaluate --runs 5             # ~30-45 min; prints metrics table and target checks
Get-Content evaluation\results\final\summary.md
# spot-check: pick one S2 run's report.json and confirm findings match ground_truth.json S2
```

## Out of scope

New features. Only bug fixes found by evaluation (each with a regression test).
