# Phase 5 — Advisory (npm audit) Integration and Real Packages

| Field | Value |
|---|---|
| Milestone at exit | — (feeds M3) |
| Day / effort | D3 Fri midday, ~3 h (P5a can start D2 in parallel) |
| Branch | `phase/5-advisories` |
| Depends on | P5a: Phase 0 only. P5b: Phase 3 |

## Goal

Proposal objective "Review known warnings. Summarize an existing npm audit report and clearly
state when that check is unavailable." Record advisories during preparation, summarize them
accurately, show unavailability explicitly, and add the two real packages (lodash, minimist) to
the catalog so they can be scanned in the sandbox.

## Read before starting

`DATA-CONTRACTS.md` §1, §6, `TARGET-PACKAGES.md` §2–3, ADR-0005, `SAFETY-POLICY.md` (host-side npm
rules), `CLI-SPEC.md` (`prep`, `advisory`).

## Tasks

**P5a — pure Python (can run in parallel with Phases 2–3)**
- [x] **P5.1** `prep/vendor.py`: metadata check `npm view <spec> dependencies scripts --json`
  (must have no dependencies and no install scripts, else abort with message), then
  `npm pack <spec> --ignore-scripts --pack-destination targets/vendor`; hash into lock file.
- [x] **P5.2** `prep/advisories.py`: per real version, temp dir (`tempfile.TemporaryDirectory`),
  write `package.json` `{"name":"ps-audit-probe","version":"0.0.0","private":true,"dependencies":{"<name>":"<exact version>"}}`,
  run `npm install --package-lock-only --ignore-scripts --no-audit --no-fund`, then
  `npm audit --json`; save stdout verbatim to `targets/advisories/<name>@<version>.json` and
  `.meta.json`. Treat audit exit code 1 as normal.
- [x] **P5.3** `advisory/summary.py`: summarizer + unavailable states (DATA-CONTRACTS §6).
- [x] **P5.4** Test fixtures in `tests/fixtures/audit/`: the recorded real outputs (copied),
  plus hand-made `error-enolock.json` (`{"error": {"code": "ENOLOCK", "summary": "..."}}`),
  `malformed.json` (not JSON), and a zero-vulnerability report.
- [x] **P5.5** `packagescope advisory <spec>` command; `prep` wires vendor + advisories.

**P5b — integration (after Phase 3)**
- [x] **P5.6** Catalog entries for `lodash@4.17.20`, `lodash@4.17.21`, `minimist@1.2.5`,
  `minimist@1.2.8`; usage scripts `lodash.js`, `minimist.js`.
- [x] **P5.7** Advisory section filled in `report.json`; `advisory_delta` filled in comparisons;
  advisory never changes the behaviour verdict.
- [x] **P5.8** `doctor` checks vendored hashes and advisory files.
- [ ] **P5.9** *(Could)* `--fail-on-advisories`.
- [x] **P5.10** Docs/STATUS/WORKLOG/CHANGELOG. Record in WORKLOG the advisory counts as found at
  prep time (do not put them in specs).

P5.9 is deferred as an optional feature; advisories are reported without changing the behaviour
verdict. The Phase 5 required gate does not depend on this flag.

## Required tests

| ID | Level | File | Asserts |
|---|---|---|---|
| T-P5-01 | unit | `tests/unit/test_advisory_summary.py` | For **every** recorded audit file: `counts` == `metadata.vulnerabilities` exactly |
| T-P5-02 | unit | `test_advisory_summary.py` | Advisory list = deduplicated `via` objects across `vulnerabilities`; each has id/url/title/severity/range/package; string `via` entries (transitive references) are not listed as advisories |
| T-P5-03 | unit | `test_advisory_summary.py` | `recorded_at` and `npm_version` come from `.meta.json` |
| T-P5-04 | unit | `test_advisory_summary.py` | Controlled package → `unavailable/not_published` |
| T-P5-05 | unit | `test_advisory_summary.py` | Missing file → `unavailable/not_recorded` |
| T-P5-06 | unit | `test_advisory_summary.py` | Error JSON → `unavailable/npm_error` with npm's summary text |
| T-P5-07 | unit | `test_advisory_summary.py` | Malformed JSON → `unavailable/malformed` (no exception) |
| T-P5-08 | unit | `test_prep_safety.py` | Mocked subprocess: vendor/advisory prep only invokes `npm view`, `npm pack ... --ignore-scripts`, `npm install --package-lock-only --ignore-scripts ...`, `npm audit --json`; install runs only inside a temp dir |
| T-P5-09 | e2e | `tests/e2e/test_real_packages.py` | Scans of lodash 4.17.20/4.17.21 and minimist 1.2.5/1.2.8 → complete, zero findings, advisory `available` |
| T-P5-10 | unit | `test_compare.py` | Advisory delta: counts old/new, new and resolved advisory IDs; unavailable on either side handled |
| T-P5-11 | unit | `test_verdict.py` | A report with high advisories and no findings is still `NO_VIOLATIONS_OBSERVED` (advisories shown separately) |
| T-P5-12 | unit | `test_catalog.py` | Tampered vendored tarball (hash mismatch) → scan refuses, exit 4 |

## Exit gate

1. All tests pass; ruff clean.
2. `targets/vendor/*.tgz`, `targets/advisories/*.json` + `.meta.json`, lock file committed.
3. R1–R4 scans: zero findings (false-alarm check on real code).
4. Owner verification below.

Agent verification: `pytest` 262 passed / 31 skipped; integration + e2e Docker tests 31 passed;
full `pytest --docker` 293 passed. All four real targets scanned completely with zero behaviour
findings. `doctor` passed all checks; lodash 4.17.20 to 4.17.21 compared with unchanged observed
actions, two resolved advisory IDs, and no new advisory IDs.

**Delivery (all phases):** every task was committed after its checks ([GIT-WORKFLOW](../GIT-WORKFLOW.md) §2) and pushed to `phase/5-advisories`; the PR `phase/5-advisories` -> `main` is marked ready with the template filled and Level C outputs pasted; the phase is Done only after the owner merges it (merge commit).

## Reviewer verification (owner)

```powershell
packagescope prep                         # needs internet; vendors + records advisories
packagescope advisory lodash@4.17.20      # status available, counts, advisory list
packagescope advisory datefmt-demo@1.1.0  # UNAVAILABLE - not published to the npm registry
# Cross-check against the raw file:
(Get-Content targets\advisories\lodash@4.17.20.json -Raw | ConvertFrom-Json).metadata.vulnerabilities
packagescope scan lodash@4.17.20; $LASTEXITCODE    # NO_VIOLATIONS_OBSERVED (0) + advisories listed
packagescope compare lodash@4.17.20 lodash@4.17.21 # behaviour unchanged; advisory delta shown
```

## Out of scope

Live audit during scans; OSV/GitHub API; packages with dependencies.

## Pitfalls

- `npm audit` returns exit code 1 when vulnerabilities exist — not an error.
- `npm audit` v2 `via` entries can be strings (names of other vulnerable packages) or objects
  (advisories). Only objects are advisories.
- Advisory databases change; never hard-code expected counts in tests — compare against the
  recorded file.
