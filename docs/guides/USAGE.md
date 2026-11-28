# Use PackageScope

Follow [SETUP.md](SETUP.md) first. Run the commands below in PowerShell from the repository
root with `.\.venv\Scripts\Activate.ps1` active. Preparation needs registry access; scanning,
comparison, advisory lookup, reporting and evaluation use prepared inputs offline. Never run a
target package on the Windows host.

The console excerpts below were captured on the project laptop on 27–28 Nov 2026. Dynamic run IDs,
durations and image IDs change on each run. Where a block shows only selected lines, it says so.

## Find commands and check the environment

```powershell
packagescope --version
packagescope --help
```

```text
packagescope 1.0.0
usage: packagescope [-h] [--version] [-v | -q] [--repo-root PATH]
                    <command> ...
```

`--help` lists `doctor`, `env`, `prep`, `list`, `scan`, `compare`, `report`, `advisory` and
`evaluate`. Add `--help` after a subcommand for its options. Global `-v` sends debug logging
to stderr, `-q` reduces console output, and `--repo-root PATH` overrides repository discovery.

```powershell
packagescope env build
packagescope env down
packagescope env up
packagescope env status
packagescope doctor
```

Selected actual output from those commands:

```text
image   packagescope-sandbox:latest sha256:86ead216293143f42f1aa663e090433c561aca975ff6bcf0f7eb7e8a82526ac0
removed 0 container(s) and network packagescope-net
network packagescope-net (internal) created
image      packagescope-sandbox:latest sha256:86ead216293143f42f1aa663e090433c561aca975ff6bcf0f7eb7e8a82526ac0
network    packagescope-net internal
containers none
[PASS] docker cli found (29.5.3)
[PASS] docker daemon reachable (29.5.3)
[PASS] sandbox image present (sha256:86ead2162931)
[PASS] network packagescope-net present (internal)
[PASS] strace works in sandbox with hardening flags
[PASS] controlled tarballs present and match lock (4)
[PASS] vendored tarballs present and match lock (4)
[PASS] advisories recorded (4)
[PASS] python 3.13.5
[PASS] jinja2 importable
```

`env build` creates the sandbox image (`--no-cache` forces a rebuild). `env up` creates the
internal network if absent; scans also ensure it exists. `env status` reports the image,
network and any PackageScope containers. `env down` removes PackageScope containers and that
network; use it after an interrupted demo, not during a scan. `doctor` reports PASS, WARN or
FAIL with remediation hints. A FAIL returns exit 4.

## Prepare and inspect the catalog

```powershell
packagescope prep
packagescope list
```

Selected actual preparation output:

```text
built   targets/dist/datefmt-demo-1.0.0.tgz  sha256 266d6cfeee7aba7b
built   targets/dist/datefmt-demo-1.1.0.tgz  sha256 b67ab82e17b64bdc
built   targets/dist/datefmt-demo-1.2.0.tgz  sha256 252fbfc6a21f899c
built   targets/dist/datefmt-demo-1.3.0.tgz  sha256 4470645f82929b2b
lock    targets/catalog.lock.json unchanged
vendored targets/vendor/lodash-4.17.20.tgz  sha256 d2aa8c6afc3c8591
vendored targets/vendor/lodash-4.17.21.tgz  sha256 6a087ac9e5702a0c
vendored targets/vendor/minimist-1.2.5.tgz  sha256 a1800ce4d39356e9
vendored targets/vendor/minimist-1.2.8.tgz  sha256 350a76c115b393c1
```

`prep` builds controlled tarballs, checks registry metadata for each real target, packs with
scripts disabled, records npm audit snapshots if absent, and updates the SHA-256 lock. The
registry steps require internet. `--targets-only` builds just the controlled tarballs;
`--skip-vendor` and `--skip-advisories` skip those respective stages; `--refresh-advisories`
re-records existing snapshots. None of these commands installs or executes target code on the
host.

Actual `list` output:

```text
PACKAGE       VERSION  KIND        SCENARIO  TARBALL  ADVISORY
datefmt-demo  1.0.0    controlled  S1        yes      not published
datefmt-demo  1.1.0    controlled  S2        yes      not published
datefmt-demo  1.2.0    controlled  S3        yes      not published
datefmt-demo  1.3.0    controlled  S4        yes      not published
lodash        4.17.20  real        -         yes      recorded
lodash        4.17.21  real        -         yes      recorded
minimist      1.2.5    real        -         yes      recorded
minimist      1.2.8    real        -         yes      recorded
```

## Scan and compare

```powershell
packagescope scan datefmt-demo@1.3.0 --use-timeout 10
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.2.0
```

Selected actual scan output:

```text
PackageScope scan: datefmt-demo@1.3.0  (run 20261127T054723Z-datefmt-demo-1.3.0-14e4)
Verdict:      INCONCLUSIVE  (test incomplete)
Reason:       use_timed_out - The use phase reached its time limit and was stopped.
Advisories:   UNAVAILABLE - package is not published to the npm registry
Findings:     0
Phases:       install completed (3.9 s), use timed out (10.0 s)
Report:       runs\20261127T054723Z-datefmt-demo-1.3.0-14e4\report.html
```

The timeout did not become a clean result. The command returns exit 3. A `REVIEW_REQUIRED`
scan returns exit 1 even when the test completed. The `Report:` path points to standalone HTML
by default; JSON and Markdown are in the same directory.

Selected actual comparison output:

```text
PackageScope compare: datefmt-demo 1.0.0 -> 1.2.0
Headline:     1.2.0 introduces 5 new use-time actions, including 3 high-severity findings; installation behaviour is unchanged.
Status:       conclusive
Verdict:      NO_VIOLATIONS_OBSERVED -> REVIEW_REQUIRED
Actions:      added 5, phase changed 0, removed 0, unchanged 2
New findings: 7 (3 high, 4 medium) - install: 0, use: 7
Resolved:     0
Report:       runs\compare-20261127T054722Z-datefmt-demo-1.0.0-to-1.2.0\comparison.html
```

The comparison scans old then new sequentially. With `--old-run DIR` and `--new-run DIR`, it
reuses saved scan evidence instead. The report separates added, removed and phase-changed
actions. An incomplete side makes the comparison inconclusive unless findings require review.

Options shared by `scan` and `compare`:

| Option | Purpose |
|---|---|
| `--out DIR` | Parent directory for new runs (default `runs/`). |
| `--format json,md,html` | Output formats; JSON is always written. |
| `--install-timeout S`, `--use-timeout S` | Per-phase time limits. |
| `--phases install,use` | Run both phases, or choose one; a skipped phase limits coverage. |
| `--usage PATH` | Override the catalog usage script; copied and run only in the sandbox. |
| `--policy PATH` | Use another TOML policy; its hash is recorded in the manifest. |
| `--runs N` | Repeat a scan and print consistency; comparison accepts only one run per side. |

Scans cannot run concurrently: each scan's local collector uses the same `collector` network
alias. Wait for one command to finish before starting another scan or a Docker test session.

## Read recorded advisories and saved reports

```powershell
packagescope advisory lodash@4.17.20
packagescope advisory datefmt-demo@1.1.0
packagescope report docs/demo/fallback/20261126T114204Z-datefmt-demo-1.1.0-473f --format md,html
```

Selected actual output:

```text
PackageScope advisory: lodash@4.17.20
Status:       AVAILABLE (recorded 2026-11-25T19:28:35Z)
Source:       npm audit 10.9.2
Counts:       total 1; critical 0, high 1, moderate 0, low 0, info 0
PackageScope advisory: datefmt-demo@1.1.0
Status:       UNAVAILABLE - package is not published to the npm registry
wrote docs\demo\fallback\20261126T114204Z-datefmt-demo-1.1.0-473f\report.md
wrote docs\demo\fallback\20261126T114204Z-datefmt-demo-1.1.0-473f\report.html
```

The `total` is npm audit's count of vulnerable packages; individual advisory entries can be
more numerous. These snapshots were recorded at the displayed time. `report` re-renders
Markdown and HTML from saved JSON; it does not rerun the package or Docker.

## Read a report

Open the [S2 HTML example](../demo/fallback/20261126T114204Z-datefmt-demo-1.1.0-473f/report.html)
or its [Markdown equivalent](../demo/fallback/20261126T114204Z-datefmt-demo-1.1.0-473f/report.md).
Read it in this order:

![Annotated screenshot of the recorded S2 report](s2-report-annotated.png)

The numbered callouts point to:

1. **Verdict and completeness:** `REVIEW_REQUIRED` and `complete` are separate. A timeout
   would show `INCONCLUSIVE` instead.
2. **Known advisories:** `UNAVAILABLE` means this controlled package was not published. It does
   not erase the behavioural findings.
3. **Finding rows:** Rule, phase, relative time, target and process identify what was observed.
   F-001 is the credential read; F-003 is the local collector delivery.
4. **Evidence disclosure:** Expand it in the live HTML report to read the exact
   `raw/install.trace:1480` line. The screenshot shows the disclosure closed.

The screenshot was captured from the committed S2 HTML report in Microsoft Edge. The
[unannotated capture](s2-report.png) preserves the rendered source view.

| Part of report | What to check in S2 |
|---|---|
| Verdict and completeness | `REVIEW_REQUIRED`, complete. A finding needs review; a timeout would instead show an incomplete reason. |
| Known advisories | `UNAVAILABLE` because the controlled package is not published. This is separate from behavioural findings. |
| Findings and Evidence | Open F-001: `raw/install.trace:1480` contains the credential-file `openat` line. F-003 cites the collector log for confirmed fake-canary delivery. |
| Network attempts and confirmed deliveries | `203.0.113.10:80` failed with `ENETUNREACH`; `collector:8080` received a request. A `connect` alone does not prove delivery. |
| Observed actions by phase | S2's notable actions are in `install`; compare with S3's `use` actions. |
| Coverage and reproducibility | Check which usage script ran, what was not tested, and the manifest's tarball, image and policy hashes. |

Every evidence row gives a file and line number. Ordinary run directories keep the raw files;
the committed fallback retains representative S2/S3 raw traces under
[`evaluation/results/final/`](../../evaluation/results/final/). A complete test with no rule
violations observed only describes the functions exercised in that run.

## Run the evaluation

```powershell
packagescope evaluate --runs 1 --scenarios S1 --out runs/guide-evaluation-s1
```

Selected actual output:

```text
evaluation D:\Projects\Semester-Work\Semester 7\Information Security\Project\runs\guide-evaluation-s1
metric | value
-------|------
consistency | 1/1
detection rate | None
false alarms benign | 0
target | result
-------|-------
detection every run | not evaluated
false alarms zero | met
consistent | met
```

`None` and `not evaluated` mean the S1-only subset cannot measure that target. Omit
`--scenarios` for the frozen full matrix; omit `--out` for a timestamped results directory.
The accepted five-repeat [summary](../../evaluation/results/final/summary.md) and
[metrics](../../evaluation/results/final/metrics.json) are committed for inspection. Evaluation
scans run one at a time.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Command succeeded; for a scan, a complete run with no rule violations observed. `doctor` can also return 0 with WARN lines but no FAIL. |
| 1 | Findings need review (scan/compare), or an evaluation target was missed. |
| 2 | Command or package-spec usage error. |
| 3 | Incomplete scan or inconclusive comparison without review findings. |
| 4 | Environment, integrity or unexpected execution error. |

An advisory warning does not change the behavioural verdict or scan exit code. Always read the
report's separate advisory and behavioural sections.

## Add a dependency-free real package

1. Choose a specific, reviewed npm package version with no dependencies and no install
   lifecycle scripts. Inspect its source and usage surface before adding it. The preparation
   command verifies registry metadata and rejects dependencies or `preinstall`, `install` and
   `postinstall` scripts before packing. Keep the package inside the project's approved catalog.
2. Add a `kind: "real"`, `registry: true` package entry to `targets/catalog.json`, with one
   exact version, `targets/vendor/<name>-<version>.tgz`,
   `targets/advisories/<name>@<version>.json`, and a `targets/usage/<name>.js` script. Follow
   the existing lodash entry's shape. The usage script should call a few public functions,
   check their results, and exit promptly. It will run only inside the sandbox.
3. While online, run `packagescope prep`; inspect the metadata-check result, the resulting
   tarball and the updated SHA-256 entry in `targets/catalog.lock.json`. If the metadata check
   rejects the package, choose another package or version. Do not bypass the vetting check.
4. Run `packagescope list`, `packagescope doctor`, then `packagescope scan <name>@<version>`.
   Review its report and add a test before accepting it into the catalog. Never run `npm
   install <target>`, target source files, or a target usage script on the host; never use real
   credentials or mount the repository, home directory or Docker socket into the sandbox.

See the [target-package contract](../architecture/TARGET-PACKAGES.md) and
[safety policy](../security/SAFETY-POLICY.md) for the binding checks.

## Customize the policy

```powershell
Copy-Item src/packagescope/policy/default_policy.toml .\review-policy.toml
packagescope scan datefmt-demo@1.1.0 --policy .\review-policy.toml
```

Edit the copy's `sensitive_files.patterns`, install/use program allowlists,
`network.endpoint_labels`, or `noise.file_prefixes` as needed. The file uses TOML; path patterns
use `fnmatch` matching. The manifest records the policy path and SHA-256. Compare runs under
the same policy; a cross-policy comparison warns that its action delta may be misleading.
Changing noise or allowlists changes what is reported, so retain the default policy when
reproducing the committed evaluation. Policy changes do not change the Docker isolation flags.
