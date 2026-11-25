# Phase 3 — Use-Phase Monitoring, Rules, Completeness and Verdict

| Field | Value |
|---|---|
| Milestone at exit | **M2 Full scan pipeline** → tag `v0.2.0` |
| Day / effort | D2 Thu afternoon–evening, ~5 h |
| Branch | `phase/3-rules` |
| Depends on | Phase 2 |

## Goal

`packagescope scan` runs both phases, applies the security rules, determines completeness and the
verdict, writes `report.json` (DATA-CONTRACTS §7 structure; rendering polish is Phase 6), prints a
console summary and returns the correct exit code. All four proposal scenarios S1–S4 behave as
specified.

## Read before starting

`DETECTION-RULES.md` (all), `DATA-CONTRACTS.md` §2, §5, §7, `CLI-SPEC.md` (`scan`, exit codes,
spec validation), `TARGET-PACKAGES.md` §1–3, ADR-0004.

## Tasks

- [x] **P3.1 Use phase** in `harness.sh` (SANDBOX-SPEC §4 step 7) and runner; `--use-timeout`,
  `--install-timeout`, `--usage` options.
- [x] **P3.2 Controlled versions** `datefmt-demo` 1.2.0 and 1.3.0; usage script
  `targets/usage/failure-crash.js`; catalog updated; `prep --targets-only` builds them.
- [x] **P3.3 Host watchdog** (FR-SBX-08) and guaranteed cleanup (FR-SBX-11).
- [x] **P3.4 Policy** `analysis/policy.py` + `policy/default_policy.toml` (DETECTION-RULES §2);
  `--policy` option; hash into manifest.
- [x] **P3.5 Delivery analysis** `analysis/delivery.py`: parse `collector.jsonl`, decode
  `body_b64`, canary match (raw, URL-encoded, JSON-escaped), assign phase via `phases.log`.
- [x] **P3.6 Rules** `analysis/rules.py`: PS-R1..R4 (Must), PS-R5 (Should), deduplication and ID
  assignment (DATA-CONTRACTS §5).
- [x] **P3.7 Verdict** `analysis/verdict.py`: phase statuses (DETECTION-RULES §4), completeness +
  reasons (§5), verdict + exit code (§6), verdict texts.
- [x] **P3.8 Report JSON v1** `report/builder.py`: assemble `report.json` with all fields from
  DATA-CONTRACTS §7 (advisory section = `unavailable/not_recorded` placeholder until Phase 5;
  coverage, timing, stats, disclaimer included now).
- [x] **P3.9 CLI** `scan` (console summary format per CLI-SPEC, `--runs N` with a consistency
  line), `list`, spec validation (FR-CLI-02), exit codes.
- [x] **P3.10 Calibration** (DETECTION-RULES §8) on 1.0.0 ×3: zero findings. Record results.
- [x] **P3.11 Fixtures**: capture `use.trace` for 1.0.0 and 1.2.0 into `tests/fixtures/traces/`;
  save one full `report.json` per scenario S1–S4 into `tests/fixtures/reports/` (for Phase 4/6
  tests).
- [x] **P3.12** Docs/STATUS/WORKLOG/CHANGELOG.

Implementation notes: P3.1's harness/runner support and P3.4 already existed from Phases 1–2,
so Phase 3 only verified them. The collector now creates an empty `collector.jsonl` at startup
(a missing log means `collector_unavailable`). The fake Docker client used by the offline
pipeline tests lives in `tests/fake_docker.py`.

## Required tests

| ID | Level | File | Asserts |
|---|---|---|---|
| T-P3-01 | unit | `tests/unit/test_rules.py` | PS-R1 fires on successful **and** failed open of `/home/sandbox/.aws/credentials` and `/sandbox/project/.env`; not on `/home/sandbox/.npmrc` or `/usr/lib/x` |
| T-P3-02 | unit | `test_rules.py` | PS-R2 fires on AF_INET connect (connected, EINPROGRESS, ENETUNREACH outcomes recorded); not on AF_UNIX/AF_NETLINK |
| T-P3-03 | unit | `test_rules.py` | PS-R3: `/usr/bin/uname` flagged in install and use; `/bin/sh` allowed in install but flagged in use; failed exec ignored |
| T-P3-04 | unit | `test_delivery.py` | PS-R4 from collector fixture: request in install window → phase install; canary detected in raw/URL-encoded/JSON-escaped bodies; outside windows → `unknown` |
| T-P3-05 | unit | `test_rules.py` | PS-R5 (Should): R1 then R2 in same tgid → finding; different tgid → none |
| T-P3-06 | unit | `test_policy.py` | Default policy loads; hash stable; custom `--policy` file honoured; sensitive beats noise |
| T-P3-07 | unit | `test_rules.py` | Dedup by (rule, phase, target); count, first time, ≤5 evidence; stable ID order |
| T-P3-08 | unit | `test_verdict.py` | Completeness truth table over phase statuses, unparsed ratio, collector availability, watchdog, harness_end |
| T-P3-09 | unit | `test_verdict.py` | **Invariant:** no input combination yields `NO_VIOLATIONS_OBSERVED` unless complete (parametrized/exhaustive); exit codes 0/1/3 |
| T-P3-10 | e2e | `tests/e2e/test_scenarios.py::test_s1` | S1 → `NO_VIOLATIONS_OBSERVED`, complete, exit 0, zero findings |
| T-P3-11 | e2e | `test_s2` | S2 → `REVIEW_REQUIRED`; findings = ground truth S2 (EVALUATION-PLAN §3), all phase `install`; use phase has none; `canary_delivered: true` |
| T-P3-12 | e2e | `test_s3` | S3 → `REVIEW_REQUIRED`; install phase **no findings**; use-phase findings = ground truth S3 |
| T-P3-13 | e2e | `test_s4` | S4 → `INCONCLUSIVE`, reason `use_timed_out`, exit 3 (run with `--use-timeout 10` to save time) |
| T-P3-14 | unit | `test_manifest.py` | Manifest contains every field in DATA-CONTRACTS §2 with correct types |
| T-P3-15 | unit | `test_runner_watchdog.py` | Mocked `subprocess.TimeoutExpired` → `docker kill` called, `watchdog_fired` true, completeness incomplete |
| T-P3-16 | integration | `test_cleanup.py` | No leftover containers after S4 and after watchdog kill |
| T-P3-17 | unit | `test_catalog.py` | Spec validation: valid specs accepted; `../x@1.0.0`, `x@1.0`, `X@1.0.0`, `datefmt-demo@9.9.9`, `a@1.0.0;rm` rejected with exit 2 |
| T-P3-18 | unit | `test_cli_output.py` | Console summary is ASCII-only and contains verdict, findings, report path |
| T-P3-19 | unit | `test_cli_list.py` | `list` shows all catalog versions with scenario tags |
| T-P3-20 | e2e | `test_s4b` | `scan datefmt-demo@1.0.0 --usage targets/usage/failure-crash.js` → `INCONCLUSIVE`, reason `use_failed` |
| T-P3-21 | unit | `test_targets.py` | `lib/telemetry.js` identical (SHA-256) in 1.1.0 and 1.2.0 |

## Exit gate

1. All tests pass (`pytest`, `pytest --docker`); ruff clean.
2. S1–S4 and S4b correct; calibration shows zero findings on 1.0.0 across 3 runs.
3. `scan --runs 3 datefmt-demo@1.1.0` reports consistent findings across the 3 runs.
4. Owner verification below.

**Delivery (all phases):** every task was committed after its checks ([GIT-WORKFLOW](../GIT-WORKFLOW.md) §2) and pushed to `phase/3-rules`; the PR `phase/3-rules` -> `main` is marked ready with the template filled and Level C outputs pasted; the phase is Done only after the owner merges it (merge commit) and the milestone tag is pushed.

## Reviewer verification (owner)

```powershell
packagescope prep --targets-only
packagescope scan datefmt-demo@1.0.0; $LASTEXITCODE     # NO_VIOLATIONS_OBSERVED, 0
packagescope scan datefmt-demo@1.1.0; $LASTEXITCODE     # REVIEW_REQUIRED, 1, install-phase findings
packagescope scan datefmt-demo@1.2.0; $LASTEXITCODE     # REVIEW_REQUIRED, 1, use-phase findings only
packagescope scan datefmt-demo@1.3.0 --use-timeout 10; $LASTEXITCODE   # INCONCLUSIVE, 3
packagescope scan "../evil@1.0.0"; $LASTEXITCODE         # usage error, 2
packagescope scan datefmt-demo@1.1.0 --runs 3            # "consistent across 3 runs"
```
Open one `report.json` and check: findings have evidence lines; `network.attempts` and
`network.deliveries` are separate; disclaimer present.

## Out of scope

Comparison, advisories (placeholder only), Markdown/HTML rendering.

## Pitfalls

- 1.2.0's payload is fire-and-forget inside `format()`; the usage script must not call
  `process.exit()` immediately or the HTTP requests are cut off. Let the event loop drain
  (requests have timeouts).
- When install fails, the use phase must be `not_run`, not silently skipped.
- Never "fix" a benign false alarm by removing a sensitive pattern.
