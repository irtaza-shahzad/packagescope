# Requirements Specification — PackageScope

Priorities use MoSCoW: **M** = Must (release-blocking), **S** = Should, **C** = Could.
"Phase" is where the requirement is implemented (see [`../plan/ROADMAP.md`](../plan/ROADMAP.md)).
Test IDs are defined in the phase files; the full mapping is in [`TRACEABILITY.md`](TRACEABILITY.md).

Terminology is defined in [`../GLOSSARY.md`](../GLOSSARY.md). Data formats are defined in
[`../architecture/DATA-CONTRACTS.md`](../architecture/DATA-CONTRACTS.md).

---

## 1. Functional requirements

### 1.1 Environment and diagnostics (FR-ENV)

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-ENV-01 | M | `packagescope doctor` checks: Docker CLI present, daemon reachable, sandbox image present, network `packagescope-net` exists and is `internal`, strace works inside the sandbox, controlled tarballs built, vendored tarballs and advisories present | Each check prints `PASS`/`FAIL`/`WARN` with a one-line remediation; exit 0 if no FAIL, else 4 | 1 (extended in 5) |
| FR-ENV-02 | M | `packagescope env build` builds `packagescope-sandbox:latest` from `sandbox/image/` | Image exists afterwards; `docker image inspect` succeeds | 1 |
| FR-ENV-03 | M | `env up` creates the internal network if missing; `env down` removes leftover `packagescope-*` containers and the network; `env status` reports both | Idempotent: running twice is not an error | 1 |

### 1.2 Preparation (FR-PREP) — the only step that may use the internet

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-PREP-01 | M | Build controlled test packages from `targets/controlled/<name>/<version>/` into `targets/dist/<name>-<version>.tgz` deterministically (Python `tarfile`, fixed mtime/uid/gid/order, `package/` prefix) | Building twice yields identical SHA-256 | 1 |
| FR-PREP-02 | M | Vendor real packages with `npm pack <name>@<version> --ignore-scripts --pack-destination targets/vendor` and record SHA-256 in `targets/catalog.lock.json` | Tarballs present; hashes verified on every scan | 5 |
| FR-PREP-03 | M | Record advisories: in a temp dir create `package.json` with the exact dependency, run `npm install --package-lock-only --ignore-scripts --no-audit --no-fund`, then `npm audit --json`; save stdout to `targets/advisories/<name>@<version>.json` and metadata (date, npm version, exit code, stderr) to `<name>@<version>.meta.json` | Files exist for every real package version; non-zero exit of `npm audit` (vulnerabilities found) is not treated as an error | 5 |
| FR-PREP-04 | M | Preparation never executes target package code on the host | Only the three allowed npm commands are invoked, all with `--ignore-scripts` where applicable; verified by code review and a unit test that inspects the built command lines | 1, 5 |

### 1.3 Sandbox execution (FR-SBX)

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-SBX-01 | M | Each run uses a fresh container (`--rm`) from the pinned sandbox image | No container reuse; image ID recorded in manifest | 1 |
| FR-SBX-02 | M | Sandbox attaches only to the internal network `packagescope-net`; external internet is unreachable; only the per-run collector is reachable | Integration test: connection to `1.1.1.1:443` and `example.com` fails; collector request succeeds | 1 |
| FR-SBX-03 | M | Non-root user, `--cap-drop ALL`, `--security-opt no-new-privileges`, `--memory 512m --memory-swap 512m --cpus 1 --pids-limit 256`, `--init` | Integration test: `id -u` ≠ 0; `docker inspect` shows the flags | 1 |
| FR-SBX-04 | M | Only `<run>/input` (read-only copy of tarball + usage script) and `<run>/raw` (output) are mounted. Never the repo, home directory or Docker socket | Unit test on the generated `docker run` argument list | 1 |
| FR-SBX-05 | M | Per-run canary value planted in `/home/sandbox/.aws/credentials` and `/home/sandbox/.ssh/id_rsa`; canary passed on stdin, never through the environment | Integration test: package env does not contain the canary; files contain it | 1 |
| FR-SBX-06 | M | Install phase: `npm install --offline --no-audit --no-fund` of the tarball (lifecycle scripts **enabled**) under strace, with timeout (default 90 s) | `raw/install.trace`, `install.exit`, logs produced | 1 |
| FR-SBX-07 | M | Use phase: usage script under strace with timeout (default 30 s); runs only if install completed | `raw/use.trace`, `use.exit` produced; skipped with status `not_run` after failed install | 3 |
| FR-SBX-08 | M | Host watchdog: if the container exceeds install+use timeouts + 60 s, `docker kill` it and mark run incomplete | Unit test with mocked subprocess timeout | 3 |
| FR-SBX-09 | M | Record per-phase exit code, start/end epoch timestamps, stdout/stderr (file-size limited via `ulimit -f`) | Files present; phases.log parsed | 1 |
| FR-SBX-10 | M | Per-run local collector container on the same internal network, alias `collector`, port 8080, logs each request as JSON line | Integration test: POST from sandbox appears in `raw/collector/collector.jsonl` | 1 |
| FR-SBX-11 | M | All `packagescope-*` containers are removed even when a run errors | Integration test: after a forced failure, `docker ps -a` shows none | 3 |
| FR-SBX-12 | C | `scan --phases install|use|all` (default `all`) | Partial runs are labelled partial in report | 3 |

### 1.4 Trace parsing and event model (FR-MON)

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-MON-01 | M | Parse `strace -f -ttt -s 256 -yy` output: normal lines, `<unfinished ...>` / `<... resumed>` pairs, signals (`--- SIG...`), exits (`+++ exited/killed +++`), truncated last line | Unit tests for each line form; real fixtures parse with unparsed ratio < 1% | 2 |
| FR-MON-02 | M | Classify into `file` (open read/write/create), `process` (exec), `network` (connect/send to `AF_INET`/`AF_INET6`) events with success flag, return value and errno | Unit tests; `AF_UNIX`/`AF_NETLINK` are not network events | 2 |
| FR-MON-03 | M | Attribute every event to a process: pid, exe, argv (process tree from `clone`/`fork`/`vfork` + `execve`) | Unit test: postinstall child attributed to `node lib/setup.js` | 2 |
| FR-MON-04 | M | Relative timestamp `t_rel_s` from phase start | Monotonic within phase; unit test | 2 |
| FR-MON-05 | M | Normalize targets: collector IP → `collector`, `127.0.0.11:53` → `dns-resolver:53`, run-specific tokens removed | Signatures identical across repeated runs | 2 |
| FR-MON-06 | M | Every event carries evidence: trace file (relative to run dir), 1-based line number, raw line (resumed calls cite the start line and include both lines) | Unit test | 2 |
| FR-MON-07 | M | Parse statistics (total, parsed, ignored, unparsed + first 5 unparsed samples) stored in report | Present in report JSON | 2 |
| FR-MON-08 | S | Notable-file filter: file events outside policy noise prefixes become observed actions for comparison | Benign baseline produces a stable, small notable set | 2 |

### 1.5 Rules, completeness and verdict (FR-RUL)

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-RUL-01 | M | PS-R1 Sensitive file access (successful or failed open of a policy-listed path) — severity high | Positive + negative unit tests | 3 |
| FR-RUL-02 | M | PS-R2 Network attempt (any `AF_INET`/`AF_INET6` connect/send by the package's processes) — severity medium; records success/failure | Unit tests incl. blocked attempt (ENETUNREACH) | 3 |
| FR-RUL-03 | M | PS-R3 Unexpected program (successful exec not in the phase allowlist) — severity medium | Unit tests for install vs use allowlists | 3 |
| FR-RUL-04 | M | PS-R4 Confirmed delivery (collector received a request; flags whether the run's canary is in the body) — severity high | Unit test with collector log fixture | 3 |
| FR-RUL-05 | S | PS-R5 Exfiltration chain (PS-R1 followed later in the same phase by PS-R2/PS-R4 from the same process tree) — severity high | Unit test | 3 |
| FR-RUL-06 | M | Rules are configured by `src/packagescope/policy/default_policy.toml`; `--policy` overrides; policy SHA-256 recorded | Unit test loads policy; manifest has hash | 3 |
| FR-RUL-07 | M | Findings deduplicated by (rule_id, phase, target) with count, first timestamp, process, up to 5 evidence lines | Unit test | 3 |
| FR-RUL-08 | M | Completeness: `complete` iff every requested phase `completed` (exit 0, within timeout), traces present, unparsed ratio < 1%, collector log readable | Truth-table unit tests | 3 |
| FR-RUL-09 | M | Verdict: findings → `REVIEW_REQUIRED`; else incomplete → `INCONCLUSIVE`; else `NO_VIOLATIONS_OBSERVED`. Exit codes 1 / 3 / 0 | Truth-table unit tests; e2e S1–S4 | 3 |

### 1.6 Version comparison (FR-CMP)

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-CMP-01 | M | Compare two scans of the same package by phase-independent action signature: `added`, `removed`, `phase_changed`, `unchanged_count` | e2e C1, C2, C3 | 4 |
| FR-CMP-02 | M | Finding delta (`new`, `resolved`, `persisting`) and verdict change | Unit tests | 4 |
| FR-CMP-03 | M | Advisory delta (counts old vs new, new/resolved advisory IDs, or unavailability) | Unit test | 5 |
| FR-CMP-04 | M | If either run is incomplete, comparison status is `inconclusive`; actions missing from an incomplete run are listed as "not observed (run incomplete)" rather than "removed" | Unit test | 4 |
| FR-CMP-05 | M | `compare` can reuse existing run dirs (`--old-run`, `--new-run`) | Unit test with fixture reports | 4 |
| FR-CMP-06 | M | One-sentence headline (e.g. "1.1.0 introduces 5 new install-time actions, 3 high-severity findings") | Present in all formats | 4 |
| FR-CMP-07 | C | Report lifecycle scripts added/removed between versions (from `package.json` inside the tarball, read on the host without executing) | Unit test | 4 |

### 1.7 Advisories (FR-ADV)

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-ADV-01 | M | Summarize recorded `npm audit --json` (report v2): `counts` copied from `metadata.vulnerabilities` (package-level counts), plus list of advisories (source ID, GHSA/URL, title, severity, vulnerable range, package) deduplicated | Unit test: counts equal metadata exactly for every committed fixture | 5 |
| FR-ADV-02 | M | Explicit `UNAVAILABLE` with reason for: unpublished controlled package (`registry: false`), missing recorded file, npm error JSON (`error` key), malformed JSON | One unit test per reason | 5 |
| FR-ADV-03 | M | Show `recorded_at` and npm version (advisories are a point-in-time snapshot) | Present in reports | 5 |
| FR-ADV-04 | M | Advisory results never change the behaviour verdict; they are reported side by side | Unit test | 5 |
| FR-ADV-05 | C | `--fail-on-advisories <severity>` makes exit code 1 when advisories ≥ severity | Unit test | 5 |

### 1.8 Reports (FR-RPT)

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-RPT-01 | M | `report.json` per scan and `comparison.json` per comparison, with `schema_version` | Validates against `schemas/*.schema.json` (S) or structural tests (M) | 3, 6 |
| FR-RPT-02 | M | `report.md` / `comparison.md` with the section order in DATA-CONTRACTS §9 | Golden-file test | 6 |
| FR-RPT-03 | S | `report.html` / `comparison.html`: single self-contained file, inline CSS, no JS, no external requests, Jinja2 autoescape on | Test: no `http` asset references; escaped content | 6 |
| FR-RPT-04 | M | Verdict banner first. `INCONCLUSIVE` banner lists every incompleteness reason. The word "safe" never appears as a verdict | Test scans rendered output | 6 |
| FR-RPT-05 | M | Every finding shows rule, severity, phase, time, process, target and evidence (trace file:line + raw line) | Golden-file test | 6 |
| FR-RPT-06 | M | Coverage section: what was exercised and what was not | Present in all reports | 6 |
| FR-RPT-07 | M | Network attempts and confirmed deliveries in separate sections/columns | Golden-file test | 6 |
| FR-RPT-08 | M | Disclaimer: an uneventful run means only that no rule violation was observed in that completed test | Present in all formats | 6 |
| FR-RPT-09 | M | Timing section (sandbox install, sandbox use, analysis, total) | Present | 6 |
| FR-RPT-10 | M | `packagescope report <dir>` re-renders MD/HTML from JSON without re-running | Unit test | 6 |
| FR-RPT-11 | M | Untrusted strings (paths, argv, stdout, collector bodies) are escaped in HTML and placed in code spans/blocks in Markdown with backticks neutralized | XSS test with `<script>` payload | 6 |

### 1.9 CLI (FR-CLI)

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-CLI-01 | M | Commands and options exactly as in [`CLI-SPEC.md`](../architecture/CLI-SPEC.md) | `--help` matches spec | 0–7 |
| FR-CLI-02 | M | Package spec validated against `^[a-z0-9][a-z0-9._-]*@\d+\.\d+\.\d+$` and must exist in catalog | Unit test incl. path-traversal attempts (`../x@1.0.0`) | 3 |
| FR-CLI-03 | M | Exit codes: 0 no violations, 1 review required, 2 usage error, 3 inconclusive, 4 environment error | Unit tests | 3 |
| FR-CLI-04 | M | ASCII-only console output; concise summary with report paths | Test asserts `output.isascii()` | 3 |
| FR-CLI-05 | M | `list` prints catalog packages, versions, kind and scenario tags | Unit test | 3 |

### 1.10 Evaluation (FR-EVL)

| ID | Pri | Requirement | Acceptance criterion | Phase |
|---|---|---|---|---|
| FR-EVL-01 | M | `evaluation/scenarios.json` and `evaluation/ground_truth.json` define scenarios and expected findings/verdicts | Files exist; loaded by evaluator | 7 |
| FR-EVL-02 | M | `evaluate --runs N` runs each scenario N times and computes: detection rate, false alarms, unexpected extra findings, incomplete-handling correctness, consistency, timing stats, audit-summary accuracy, attempt-vs-delivery table | `metrics.json` + `summary.md` written | 7 |
| FR-EVL-03 | M | Results written to `evaluation/results/<timestamp>/`; the final accepted run is copied to `evaluation/results/final/` and committed | Files committed | 7 |
| FR-EVL-04 | M | Failure injection: at least S4 (timeout) plus one injected failure (usage script exits non-zero via `datefmt-demo@1.3.0` usage variant, or simulated missing trace) | Reported INCONCLUSIVE | 7 |
| FR-EVL-05 | M | Evaluation never writes to ground truth or scenario files | Code review + file hash check in test | 7 |

## 2. Non-functional requirements

| ID | Pri | Category | Requirement | Acceptance criterion |
|---|---|---|---|---|
| NFR-SAFE-01 | M | Safety | No target package code executes on the host | Code review; FR-PREP-04 test |
| NFR-SAFE-02 | M | Safety | Sandbox has no internet route; only collector reachable | FR-SBX-02 test |
| NFR-SAFE-03 | M | Safety | Controlled payloads are guarded: they act only if `/etc/packagescope-sandbox` exists **and** `PACKAGESCOPE_SANDBOX=1` | Test: payload no-ops when guard env missing |
| NFR-SAFE-04 | M | Safety | Canary secrets are fake, random per run, and never real credential formats tied to real accounts | Code review |
| NFR-SAFE-05 | M | Safety | No leftover containers after any run, including failures | FR-SBX-11 test |
| NFR-REP-01 | M | Reproducibility | `manifest.json` records package hash, usage-script hash, image ID, node/npm/strace/docker versions, limits, policy hash, canary ID, timestamps, repeat index | Present and complete |
| NFR-REP-02 | M | Reproducibility | Same input → same finding signatures and verdict across repeated runs | Consistency metric = 100% |
| NFR-REP-03 | M | Reproducibility | JSON output sorted deterministically | Unit test: double render byte-identical (excluding timestamps) |
| NFR-PERF-01 | S | Performance | Typical scan (install + use + analysis) < 60 s on the owner's laptop | Measured in evaluation |
| NFR-PERF-02 | M | Performance | Parsing a 20k-line trace < 3 s | Unit benchmark test |
| NFR-OFF-01 | M | Offline | After `prep` and `env build`, all scan/compare/evaluate/report commands work with the host offline | Rehearsal with Wi-Fi off |
| NFR-PORT-01 | M | Portability | Works on Windows 10 + Docker Desktop (WSL2) with paths containing spaces | Rehearsal on owner's path |
| NFR-PORT-02 | S | Portability | Unit tests pass on Linux (GitHub Actions) | CI green |
| NFR-MAINT-01 | M | Maintainability | `ruff check` and `ruff format --check` clean; type hints on public functions | CI |
| NFR-MAINT-02 | M | Maintainability | Line coverage ≥ 80% for `trace`, `analysis`, `advisory`, `report` packages | `pytest --cov` |
| NFR-USE-01 | M | Usability | Errors explain the cause and the fix (e.g. "Docker Desktop is not running. Start it and retry.") | Manual review |
| NFR-USE-02 | M | Usability | A non-expert can identify the verdict, the riskiest finding and its evidence within 2 minutes of opening a report | Owner walkthrough |
| NFR-SEC-01 | M | Security | Reports escape untrusted content (FR-RPT-11) | XSS test |
| NFR-SEC-02 | M | Security | Package spec validation prevents path traversal into the filesystem (FR-CLI-02) | Unit test |
| NFR-SEC-03 | M | Security | No secrets committed; `.gitignore` covers runs, venv, dist | Review |
| NFR-DOC-01 | M | Documentation | Deliverables: source code, setup/run instructions, architecture documentation, security analysis, controlled test packages, readable + machine-readable reports | Submission checklist |
