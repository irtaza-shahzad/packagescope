# Traceability Matrix

Links every commitment in the approved proposal and the course brief to requirements, the phase that
implements them, the tests that verify them, and the evidence an evaluator can inspect. Agents:
when you complete a gate, fill the **Status** column (`done` / `partial` / `cut`) and keep test IDs
accurate.

## 1. Proposal commitments

| # | Proposal statement (abridged) | Requirements | Phase | Tests | Evidence | Status |
|---|---|---|---|---|---|---|
| P1 | Summarize an existing npm audit report | FR-ADV-01, FR-ADV-03 | 5 | T-P5-01..03 | `report.md` advisory section; `targets/advisories/*.json` | done |
| P2 | Clearly state when that check is unavailable | FR-ADV-02 | 5 | T-P5-04..07 | Controlled package reports show `UNAVAILABLE` + reason | done |
| P3 | Record file access, launched programs, network attempts during installation and use | FR-SBX-06/07, FR-MON-01..07 | 1–3 | T-P1-05, T-P2-*, T-P3-10..13 | `raw/*.trace`, `events.jsonl`, findings with evidence | done |
| P4 | Highlight newly observed actions | FR-CMP-01 | 4 | T-P4-01, T-P4-05 | `comparison.md` "Added actions" | done |
| P5 | Changes in when those actions occur | FR-CMP-01 (`phase_changed`), FR-MON-04 | 4 | T-P4-02, T-P4-07 | C3 comparison shows install → use | done |
| P6 | Apply simple security rules | FR-RUL-01..07 | 3 | T-P3-01..07 | `DETECTION-RULES.md`; findings | done |
| P7 | Show evidence | FR-MON-06, FR-RPT-05 | 2, 6 | T-P2-08, T-P6-03 | Trace file:line + raw line in reports | done |
| P8 | Identify incomplete tests; a failed test never appears clean | FR-RUL-08/09, FR-RPT-04, FR-EVL-04 | 3, 6, 7 | T-P3-08/09, T-P3-13, T-P6-04, T-P7-04 | S4 report `INCONCLUSIVE` | done |
| P9 | Windows + Docker Desktop + WSL2; isolated Linux container | FR-SBX-01..04, NFR-PORT-01 | 1 | T-P1-01..04 | `SANDBOX-SPEC.md`; `doctor` output | done |
| P10 | Advisories during preparation, separate from execution | FR-PREP-03, NFR-OFF-01 | 5 | T-P5-08, rehearsal | `prep` command; offline demo | done |
| P11 | strace records selected OS actions | FR-MON-01 | 1–2 | T-P1-05, T-P2-* | strace flags in `SANDBOX-SPEC.md` §5 | done |
| P12 | Python organizes records, applies rules, compares versions | Architecture | 2–4 | all unit tests | `src/packagescope/` | done |
| P13 | Logging and rule checks work without an LLM | Scope | all | n/a | No LLM dependency in `pyproject.toml` | done |
| P14 | Each selected package has a short usage script | FR-SBX-07, TARGET-PACKAGES | 3, 5 | T-P3-10, T-P5-09 | `targets/usage/*.js` | done |
| P15 | Three to five selected packages on Linux | TARGET-PACKAGES | 1, 3, 5 | T-P5-09 | `targets/catalog.json` (3 packages) | done |
| P16 | Four controlled test scenarios | FR-EVL-01 | 3, 7 | T-P3-10..13, T-P7-* | `evaluation/scenarios.json` | done |
| P17 | Command-line interface and readable report | FR-CLI-*, FR-RPT-02/03 | 0–6 | T-P0-02, T-P6-* | `packagescope --help`; `report.md/html` | done |
| P18 | Small rule set: sensitive files, network attempts, permitted programs | PS-R1, PS-R2, PS-R3 | 3 | T-P3-01..03 | `default_policy.toml` | done |
| P19 | Fake secrets, local test server, internet blocked | FR-SBX-02/05/10, NFR-SAFE-03 | 1 | T-P1-02/03/07/09 | Canary files, collector log, payload guard | done |
| P20 | Time and resource limits; no personal host files or real credentials | FR-SBX-03/04/08 | 1, 3 | T-P1-04, T-P1-08, T-P3-15 | `docker run` args in manifest | done |
| P21 | Package versions and test inputs recorded for repeatability | NFR-REP-01 | 1, 3 | T-P3-14 | `manifest.json` | done |
| P22 | Main demo: ordinary vs updated version that reads fake credentials and sends a test value | Scenario C1 | 4 | T-P4-05 | `DEMO-SCRIPT.md` step 3 | done |
| P23 | Same action only when package is used | Scenario S3 / C2 | 3, 4 | T-P3-12, T-P4-06 | `DEMO-SCRIPT.md` step 4 | done |
| P24 | Evaluate permitted, install-time, use-time, incomplete | S1–S4 | 7 | T-P7-* | `evaluation/results/final/summary.md` | done |
| P25 | Measure detection, false alarms, analysis time, consistency | FR-EVL-02 | 7 | T-P7-01..06 | `metrics.json` | done |
| P26 | Vulnerability summary checked against original npm audit output | FR-ADV-01, FR-EVL-02 | 5, 7 | T-P5-01, T-P7-07 | Audit-accuracy table | done |
| P27 | Network attempts and delivery confirmed reported separately | FR-RUL-02/04, FR-RPT-07 | 3, 6 | T-P3-02/04, T-P6-06 | Separate report sections | done |
| P28 | Results limited to selected packages/exercised functions; uneventful ≠ safe | FR-RPT-06/08 | 6 | T-P6-05 | Coverage + disclaimer sections | done |
| P29 | Development order: env → one file-access detection → use monitoring, comparison, rules → advisories → examples → docs | Roadmap | 0–8 | gates | `ROADMAP.md` order mirrors this | done |
| P30 | Reliable core over styling/extra packages | Cut list | all | n/a | `SCOPE.md` §5 | done |
| P31 | Deliverables: source, controlled test packages, readable + machine-readable reports, setup instructions, architecture docs, security analysis (findings, performance, limitations) | NFR-DOC-01 | 8 | Submission checklist | Source and promised docs are present; the `v1.0.0` tag is a separate release step after merge | done |
| P32 | Out of scope: discovery, live malware, auto fixes, other ecosystems, dashboard | SCOPE §4 | all | review | `SCOPE.md` | done |

## 2. Course brief requirements

| # | Brief requirement | Where satisfied | Status |
|---|---|---|---|
| B1 | Prototype security product (security automation tool) | Whole project | done |
| B2 | Project source code | `src/`, `sandbox/`, `targets/`, `tests/` | done |
| B3 | Instructions on how to run the code | `README.md`, `docs/guides/SETUP.md`, `docs/guides/USAGE.md` (Phase 8) | done |
| B4 | Documentation about the project architecture | `docs/architecture/ARCHITECTURE.md` (as-built in Phase 8) + specs + ADRs | done |
| B5 | Security analysis: findings, results, performance, lessons | `docs/security/SECURITY-ANALYSIS.md` (Phase 7–8) | done |
| B6 | Submit on Google Classroom by 29 Nov | Owner submission pending; see `SUBMISSION-CHECKLIST.md` | partial |
| B7 | Add project details to the course Google Sheet | Owner entry pending; see `SUBMISSION-CHECKLIST.md` | partial |
| B8 | In-person evaluation from 30 Nov | Demo helper and notes prepared; scheduled presentation remains | partial |
| B9 | Team contribution statement (teams only) | Not required — individual project | n/a |
