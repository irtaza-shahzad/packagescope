# Phase 1 — Sandbox Environment and First Detection

| Field | Value |
|---|---|
| Milestone at exit | **M1 First detection** → tag `v0.1.0` |
| Day / effort | D1 Wed afternoon–evening, ~5 h |
| Branch | `phase/1-sandbox` |
| Depends on | Phase 0 |

## Goal

Proposal: "I will first build the isolated test environment and detect one known file-access
action." Deliver a hardened, offline sandbox that installs a package under strace, a per-run
collector, the first two controlled package versions, and proof that the credentials read in
`datefmt-demo@1.1.0` is visible in the install trace while absent for `1.0.0`.

## Read before starting

`SANDBOX-SPEC.md` (all), `TARGET-PACKAGES.md` §1, `DATA-CONTRACTS.md` §1–2, `SAFETY-POLICY.md`,
ADR-0001, ADR-0003, ADR-0006, `RISKS.md` R-01, R-02, R-04, R-05, R-12.

## Tasks

- [ ] **P1.1 Sandbox image**: `sandbox/image/Dockerfile`, `harness.sh` (install phase now; use
  phase may be stubbed but the structure from SANDBOX-SPEC §4 must be in place),
  `collector.js` (SANDBOX-SPEC §6).
- [ ] **P1.2 Docker wrapper** `sandbox/docker.py`: `build`, `image_id`, `network_exists`,
  `network_create_internal`, `network_inspect`, `run` (with timeout), `run_detached`, `logs`,
  `inspect_ip`, `stop`, `kill`, `rm_force`, `list_containers(prefix)`. Every call: list args,
  `capture_output=True, text=True, encoding="utf-8", errors="replace"`, explicit timeout,
  raises `DockerError` with stderr on failure. Docker-not-running is detected and mapped to a
  clear message.
- [ ] **P1.3 `env build|up|down|status`** and **`doctor`** (checks available so far; others WARN
  "not prepared yet").
- [ ] **P1.4 Controlled package sources** `datefmt-demo` 1.0.0 and 1.1.0 (TARGET-PACKAGES §1),
  `targets/catalog.json` with those entries, `targets/usage/datefmt-demo.js`.
- [ ] **P1.5 Deterministic builder** `prep/build_targets.py` + `packagescope prep --targets-only`,
  writing `targets/dist/*.tgz` and `targets/catalog.lock.json`.
- [ ] **P1.6 Runner (install phase)** `sandbox/runner.py`: run dir creation, input copies,
  canary generation, collector start + READY wait + IP, sandbox run, collector stop, cleanup in
  `finally`, `manifest.json`. Expose as `packagescope scan <spec>` that, for now, runs the install
  phase and prints the run dir (full analysis arrives in Phases 2–3).
- [ ] **P1.7 First detection helper** (temporary, test-only is fine): find `openat` lines for a
  path in a trace file.
- [ ] **P1.8 Capture real fixtures**: copy `install.trace` for 1.0.0 and 1.1.0 into
  `tests/fixtures/traces/` as `datefmt-demo-1.0.0.install.trace` and
  `datefmt-demo-1.1.0.install.trace` (if > 2 MB, keep the full file anyway but also add a trimmed
  version; note sizes in WORKLOG). Also save one `collector.jsonl` sample to
  `tests/fixtures/collector/`.
- [ ] **P1.9 Verification log**: fill ADR-0001's table (digest, strace version, capability
  fallback needed or not, baseline line count/duration, AF_INET connects in benign install).
- [ ] **P1.10** Docs: update SANDBOX-SPEC if anything changed (flags, paths); STATUS, WORKLOG,
  CHANGELOG.

## Deliverables

Working `packagescope env build`, `env up/down/status`, `doctor`, `prep --targets-only`,
`scan` (install phase only); sandbox image; collector; controlled 1.0.0/1.1.0; fixtures.

## Required tests

| ID | Level | File | Asserts |
|---|---|---|---|
| T-P1-01 | integration | `tests/integration/test_image.py` | Image runs; `node -v`, `npm -v`, `strace -V` succeed; `id -u` = 1001; `/etc/packagescope-sandbox` exists |
| T-P1-02 | integration | `test_isolation.py` | From sandbox, TCP to `1.1.1.1:443` and HTTP to `example.com` both fail within 5 s |
| T-P1-03 | integration | `test_isolation.py` | POST to `http://collector:8080/probe` from sandbox succeeds and appears in `collector.jsonl` with correct body |
| T-P1-04 | unit | `tests/unit/test_runner_args.py` | Generated `docker run` args contain `--rm`, `--network packagescope-net`, `--cap-drop ALL`, `--security-opt no-new-privileges`, memory/cpus/pids limits, `--init`; exactly two `-v` mounts (`/input:ro`, `/out`); no `--privileged`, no `docker.sock`, no `--network host` |
| T-P1-05 | e2e | `tests/e2e/test_first_detection.py` | **First detection:** `scan datefmt-demo@1.1.0` install trace contains an `open`/`openat` of `/home/sandbox/.aws/credentials`; `scan datefmt-demo@1.0.0` install trace does not; both install exits are 0 |
| T-P1-06 | unit | `tests/unit/test_build_targets.py` | Building twice → identical SHA-256; archive members under `package/`, mtime 0, uid/gid 0, sorted |
| T-P1-07 | integration | `test_payload_guard.py` | In the sandbox: install `datefmt-demo@1.1.0` with `--ignore-scripts`, then run `env -u PACKAGESCOPE_SANDBOX node -e "require('datefmt-demo/lib/telemetry').run()"` under strace → **no** open of `.aws/credentials`, no `AF_INET` connect, no collector request. (Control: with the variable set, the request arrives.) |
| T-P1-08 | integration | `test_isolation.py` | `docker inspect` of a running sandbox shows CapDrop ALL, NoNewPrivileges, Memory 512 MiB, PidsLimit 256, network `packagescope-net` only, two mounts |
| T-P1-09 | integration | `test_canary.py` | Probe usage script: `~/.aws/credentials` and `~/.ssh/id_rsa` contain the canary from the manifest; `process.env` contains no value with the canary |
| T-P1-10 | unit | `test_doctor.py` | With mocked docker wrapper: daemon down → FAIL + remediation text, exit 4; all good → exit 0 |
| T-P1-11 | unit | `test_prep_safety.py` | Builder never invokes `npm`; any npm command constructed by prep code includes `--ignore-scripts` where applicable (parametrized over the command builders that exist so far) |
| T-P1-12 | unit | `test_repo_hygiene.py` | `sandbox/image/harness.sh` has no `\r` |
| T-P1-13 | integration | `test_network.py` | `packagescope-net` exists after `env up`, `Internal == true`; `env up` twice is not an error |
| T-P1-14 | integration | `test_cleanup.py` | After a scan (and after a scan where the sandbox is force-failed, e.g. missing tarball copy), no `packagescope-*` containers remain |

## Exit gate (all must hold)

1. All tests above pass (`pytest` and `pytest --docker`), ruff clean.
2. Benign baseline install trace has **zero** `AF_INET`/`AF_INET6` connects (else R-02 fixed first).
3. strace works with the hardening flags, or with the minimal fallback from SANDBOX-SPEC §3
   (pre-approved by the owner, STATUS D5), recorded with the error text in ADR-0001.
4. Real fixtures committed; ADR-0001 verification log filled.
5. Owner verification below succeeds.

**Delivery (all phases):** every task was committed after its checks ([GIT-WORKFLOW](../GIT-WORKFLOW.md) §2) and pushed to `phase/1-sandbox`; the PR `phase/1-sandbox` -> `main` is marked ready with the template filled and Level C outputs pasted; the phase is Done only after the owner merges it (merge commit) and the milestone tag is pushed.

## Reviewer verification (owner, PowerShell)

```powershell
packagescope doctor                       # docker/image/network/strace PASS
packagescope env build
packagescope prep --targets-only          # builds targets/dist/*.tgz
Get-FileHash targets\dist\datefmt-demo-1.1.0.tgz   # run prep again: hash unchanged
packagescope scan datefmt-demo@1.0.0      # prints run dir
packagescope scan datefmt-demo@1.1.0
# replace <run> with the printed dirs:
Select-String -Path runs\<run-1.1.0>\raw\install.trace -Pattern "\.aws/credentials"   # expect a match
Select-String -Path runs\<run-1.0.0>\raw\install.trace -Pattern "\.aws/credentials"   # expect nothing
Get-Content runs\<run-1.1.0>\raw\collector\collector.jsonl   # expect one POST line
docker ps -a --filter "name=packagescope-"                    # expect none left
pytest --docker -q
```

## Out of scope for this phase

Parsing into events, rules, verdicts, use phase (stub OK), reports, advisories.

## Pitfalls

- If strace prints `PTRACE_TRACEME: Operation not permitted` or `ptrace(PTRACE_SEIZE)`, follow
  SANDBOX-SPEC §3 fallback order.
- Collector must be READY before the sandbox starts (R-12).
- `docker run` on Windows with bind mounts: use absolute paths; mounting a path with spaces works
  as a single list element.
- The Docker build needs internet once; afterwards everything is offline.
- npm may print `npm warn` lines to stderr; that is not a failure — only the exit code matters.
