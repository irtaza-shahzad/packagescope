# Test Strategy

## 1. Principles

1. **Every phase has a gate** made of automated tests (listed with IDs in each phase file) plus
   owner verification steps. A phase is not done until its gate passes.
2. **Analysis logic is tested without Docker.** Parser, rules, verdict, comparison, advisory
   summary and renderers are pure functions over fixtures → fast unit tests that run in CI.
3. **Behaviour claims are tested end to end with Docker.** Each scenario's expected result is an
   e2e test against the real sandbox.
4. **Real data beats imagined data.** Parser tests use real strace captures from Phase 1/3, and
   advisory tests use real recorded `npm audit` output.
5. **Safety and honesty invariants are tests**, not just docs: no clean verdict for incomplete
   runs, sandbox flags present, no host execution of package code, output escaping.

## 2. Test levels

| Level | Folder | Needs Docker | Runs in CI | Typical runtime | Purpose |
|---|---|---|---|---|---|
| Unit | `tests/unit/` | No | Yes | < 10 s total | Pure logic, contracts, invariants, renderers |
| Integration | `tests/integration/` | Yes | Optional (Should) | 1–3 min | Image, isolation, collector, cleanup, docker wrapper |
| End-to-end | `tests/e2e/` | Yes | No | 3–8 min | Scenarios S1–S4b, R1–R4, C1–C3, self-compare, evaluate smoke |
| Evaluation | `packagescope evaluate` | Yes | No | 30–45 min | Metrics for the security analysis (Phase 7) |
| Manual | phase files "Reviewer verification" | Yes | No | 10–20 min per gate | Owner acceptance |

## 3. Running tests

```powershell
pytest                                   # unit tests only (docker tests skipped)
pytest --docker                          # everything (Docker Desktop running, image built, prep done)
pytest --docker tests/integration        # one level
pytest -k "rules or verdict"             # by keyword
pytest --cov=packagescope --cov-report=term-missing
```

`tests/conftest.py`:
- adds `--docker` flag; skips `@pytest.mark.docker` tests without it;
- session fixture `sandbox_ready` that runs `doctor` checks once and fails fast with a clear message;
- fixture `repo_root`, `fixtures_dir`, `tmp_runs_dir` (e2e tests write runs into `tmp_path`, not `runs/`).

### 3.1 Checks before committing

Tests are run **before every commit**, at the level defined in
[`../plan/GIT-WORKFLOW.md`](../plan/GIT-WORKFLOW.md) §2:

| Level | When | Runs |
|---|---|---|
| A | Every commit | `ruff check .`, `ruff format --check .`, `pytest` |
| B | Sandbox / prep / targets / e2e-covered changes; first push of the day; before asking for review | A + `pytest --docker tests/integration tests/e2e` |
| C | Before marking a PR ready and before merge | Full `pytest --docker` + phase reviewer verification |

The result goes into the commit message's `Checks:` line and, for Level C, into the PR body.

## 4. Fixtures

| Folder | Content | Source |
|---|---|---|
| `tests/fixtures/traces/` | Real `install.trace`/`use.trace` for datefmt-demo versions; synthetic snippets for edge cases (`edge-unfinished.trace`, `edge-escapes.trace`, ...) | Phase 1, 3 (real); Phase 2 (synthetic) |
| `tests/fixtures/collector/` | `collector.jsonl` samples (with and without canary, URL-encoded, JSON-escaped) | Phase 1, 3 |
| `tests/fixtures/audit/` | Recorded `npm audit --json` outputs, error and malformed cases | Phase 5 |
| `tests/fixtures/reports/` | `report.json` per scenario, `comparison.json` per comparison, golden `.md` | Phase 3, 4, 6 |

Rules: fixtures are committed; never regenerate a golden file just to make a test pass — inspect
the diff and record why it changed in WORKLOG.

## 5. Coverage targets

| Package | Line coverage |
|---|---|
| `packagescope.trace` | ≥ 85% |
| `packagescope.analysis` | ≥ 85% |
| `packagescope.advisory` | ≥ 90% |
| `packagescope.report` | ≥ 80% |
| `packagescope.sandbox`, `cli` | best effort (covered by integration/e2e) |

## 6. Invariant tests (must exist by the end of the phase in brackets)

| Invariant | Test IDs |
|---|---|
| Sandbox always uses hardening flags and only two mounts [1] | T-P1-04, T-P1-08 |
| External internet unreachable from sandbox [1] | T-P1-02 |
| Payload is a no-op outside the sandbox guard [1] | T-P1-07 |
| Host prep never runs package scripts [1, 5] | T-P1-11, T-P5-08 |
| No leftover containers [1, 3] | T-P1-14, T-P3-16 |
| Incomplete is never clean [3, 6, 7] | T-P3-09, T-P6-04, T-P7-04 |
| Advisory summary equals npm audit metadata [5, 7] | T-P5-01, T-P7-07 |
| Reports escape untrusted content [6] | T-P6-08, T-P6-09 |
| Deterministic outputs [6] | T-P6-11 |
| Evaluation never edits ground truth [7] | T-P7-08 |

## 7. Defect handling

- Every bug found after its phase gate gets a regression test with the bug's trigger.
- Log notable defects in WORKLOG ("Open issues") until fixed.
- A failing test on `main` blocks new feature work until fixed.

## 8. Test naming and IDs

`test_<behaviour>()` with the phase test ID in the docstring:

```python
def test_incomplete_run_is_never_reported_clean(status_combo):
    """T-P3-09"""
```

`TRACEABILITY.md` maps proposal statements → requirements → these IDs.
