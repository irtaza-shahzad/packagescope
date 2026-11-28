# CLI Specification

Entry points: console script `packagescope` and `python -m packagescope`. Parser: `argparse` with
subcommands. All console output is **ASCII only**.

## 1. Global options

| Option | Meaning |
|---|---|
| `--version` | Print `packagescope <version>` and exit 0 |
| `-v`, `--verbose` | DEBUG logging to stderr |
| `-q`, `--quiet` | Only the final summary line and errors |
| `--repo-root PATH` | Override repository root discovery (default: walk up from CWD until `pyproject.toml` + `targets/catalog.json` are found) |

## 2. Exit codes

| Code | Meaning |
|---|---|
| 0 | Success; for scan/compare: `NO_VIOLATIONS_OBSERVED` / no new findings, conclusive |
| 1 | `REVIEW_REQUIRED` (scan) / new findings or new verdict REVIEW_REQUIRED (compare) |
| 2 | Usage error (argparse default; invalid package spec; unknown package/version) |
| 3 | `INCONCLUSIVE` (scan) / inconclusive comparison without new findings |
| 4 | Environment error (Docker missing/not running, image/network missing, hash mismatch, missing prep artefacts, internal error) |

For `evaluate`: 0 if all targets met, 1 if any target missed, 4 on environment error.
For `doctor`: 0 if no FAIL, 4 otherwise.

## 3. Commands

### `packagescope doctor`
Runs checks and prints one line each: `[PASS] docker cli found (29.5.3)`, `[FAIL] docker daemon
not reachable -> start Docker Desktop and retry`, `[WARN] advisories not recorded for
minimist@1.2.8 -> run 'packagescope prep'`.
Checks: docker CLI; daemon; image present (+ ID); network present and `internal=true`; strace
works in sandbox (`docker run --rm --network packagescope-net ... --entrypoint strace image -f -o /dev/null true`);
controlled tarballs built and hashes match lock; vendored tarballs present and hashes match;
advisories recorded; Python version; `jinja2` importable.

### `packagescope env build | up | down | status`
- `build [--no-cache]`: `docker build -t packagescope-sandbox:latest sandbox/image`.
- `up`: create `packagescope-net` (`--internal`) if missing.
- `down`: remove containers named `packagescope-*` and the network.
- `status`: image ID, network state, running `packagescope-*` containers.

### `packagescope prep [--targets-only] [--skip-vendor] [--skip-advisories]`
Host-side preparation. Steps: build controlled tarballs → vendor real tarballs (`npm pack
--ignore-scripts`, internet) → record advisories (`npm audit --json`, internet) → write
`targets/catalog.lock.json`. Prints what was done; safe to re-run (idempotent; re-records
advisories only with `--refresh-advisories`).

### `packagescope list`
Table: package, version, kind, scenario, tarball present (yes/no), advisory status
(`not published` for `registry: false`, else `recorded` / `not recorded` depending on whether the
catalog's advisory file exists). Sorted as in the catalog (package, then version).

### `packagescope scan <name@version> [options]`

| Option | Default | Meaning |
|---|---|---|
| `--runs N` | 1 | Repeat N times (separate run dirs); summary shows consistency |
| `--out DIR` | `runs/` | Parent directory for run dirs |
| `--format LIST` | `json,md,html` | Comma list of `json`, `md`, `html` (`json` always written) |
| `--install-timeout S` | 90 | Install-phase limit (seconds) |
| `--use-timeout S` | 30 | Use-phase limit (seconds) |
| `--usage PATH` | catalog | Override usage script (evaluation failure injection; runs only in sandbox) |
| `--policy PATH` | built-in | Alternative policy TOML |
| `--phases LIST` | `install,use` | *(Could)* `install`, `use` or both |

Advisories remain informational in v1.0.0: no advisory-severity exit threshold is implemented.
The CLI does not advertise the earlier proposed `--fail-on-advisories` option.

Console summary (example, abridged from a real run):
```
PackageScope scan: datefmt-demo@1.1.0  (run 20261125T074507Z-datefmt-demo-1.1.0-4f68)
Verdict:      REVIEW_REQUIRED  (test complete)
Advisories:   UNAVAILABLE - package is not published to the npm registry
Findings:     7 (3 high, 4 medium) - install: 7, use: 0
  [HIGH]   PS-R1 install +4.83s read /home/sandbox/.aws/credentials (node lib/setup.js)
  [HIGH]   PS-R4 install +4.90s delivery to collector:8080 (canary delivered)
  [MEDIUM] PS-R2 install +4.86s network attempt 203.0.113.10:80 (failed: ENETUNREACH) (node lib/setup.js)
  ...
Phases:       install completed (5.3 s), use completed (0.1 s)
Traces:       install 2089 trace lines, 0 unparsed; use 33 trace lines, 0 unparsed
Report:       runs\20261125T074507Z-datefmt-demo-1.1.0-4f68\report.json
Time:         12.1 s (sandbox 8.2 s, analysis 0.4 s)
```
- Findings are listed in finding-ID order (severity, phase, time). Labels are padded to 14
  characters; output is plain ASCII (non-ASCII characters become `?`).
- An incomplete run adds one `Reason:` line per code (`use_timed_out - The use phase reached its
  time limit and was stopped.`); a `partial` run shows `Note:` for the skipped phase.
- `Report:` points to `report.json` until Markdown/HTML rendering lands (Phase 6), then to
  `report.html`.
- `--runs N` prints one summary per run, then
  `Consistency:  consistent across N runs (<VERDICT> xN; identical findings)` or
  `NOT consistent ... (<k> distinct finding sets)`; findings are compared by
  (rule, phase, target). The exit code is 1 if any run is `REVIEW_REQUIRED`, else 3 if any run is
  not 0, else 0.
- With `-q` each run prints one line:
  `<VERDICT> <spec> findings=<n> completeness=<value> report=<path>`.

### `packagescope compare <name@old> <name@new> [options]`
Same options as `scan`, plus `--old-run DIR` / `--new-run DIR` to reuse existing scan dirs.
Both specs must name the same package (else exit 2). A reused run dir must hold a scan of the
named version (else exit 2). `--runs` other than 1 is rejected (exit 2; use `scan --runs N`). Writes
`runs/compare-<ts>-<name>-<old>-to-<new>/comparison.{json,md,html}` (`comparison.json` only
until Phase 6). For each version it scans, it prints the scan's `-q` line first. Console
summary:
```
PackageScope compare: datefmt-demo 1.0.0 -> 1.1.0
Headline:     1.1.0 introduces 6 new install-time actions, including 3 high-severity findings.
Status:       conclusive
Verdict:      NO_VIOLATIONS_OBSERVED -> REVIEW_REQUIRED
Actions:      added 6, phase changed 0, removed 0, unchanged 4
New findings: 7 (3 high, 4 medium) - install: 7, use: 0
  [HIGH]   PS-R1 install /home/sandbox/.aws/credentials
  ...                                    (at most 5, then "... N more in the report")
Resolved:     0
Lifecycle:    +postinstall
Report:       runs\compare-...\comparison.json
Old run:      runs/<id>
New run:      runs/<id>
```
An inconclusive comparison adds `Reason:` lines (`new:use_timed_out`); a policy difference adds
`Warning: policy_mismatch ...`. With `-q` it prints one line:
`<CONCLUSIVE|INCONCLUSIVE> <name> <old> -> <new> added=N phase_changed=N removed=N new_findings=N report=<path>`.
Exit code: `comparison.json` `exit_code` (DATA-CONTRACTS §8).

### `packagescope report <dir> [--format LIST]`
Re-renders `report.json` or `comparison.json` in `<dir>` to MD/HTML without re-running anything.

### `packagescope advisory <name@version>`
Prints the advisory summary (status, counts, advisories) from recorded data. No network.

### `packagescope evaluate [--runs N] [--scenarios LIST] [--out DIR]`
Runs scenarios from `evaluation/scenarios.json` (default all, `--runs` default from file = 5),
compares against `evaluation/ground_truth.json`, writes `evaluation/results/<ts>/` (or `--out`):
`metrics.json`, `summary.md`, `runs.csv`, and copies of per-scenario reports. Prints the metrics
table and whether each target in `EVALUATION-PLAN.md` was met.

## 4. Package spec validation

Regex `^[a-z0-9][a-z0-9._-]*@\d+\.\d+\.\d+$`; name and version must exist in the catalog. Invalid
input → exit 2 with message `invalid package spec '<x>': expected name@MAJOR.MINOR.PATCH from the
catalog (see 'packagescope list')`. Specs are never used to build filesystem paths directly; paths
always come from the catalog.
