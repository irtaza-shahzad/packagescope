# PackageScope report - `datefmt-demo@1.3.0`

Run ID: `20261126T114220Z-datefmt-demo-1.3.0-6c84`

Generated: `2026-11-26T11:42:37Z`

> **Verdict: `INCONCLUSIVE`** (`incomplete`)
>
> `Inconclusive: the test did not complete, so absence of findings means nothing.`

> **INCONCLUSIVE: this test did not finish.**

- `use_timed_out`: `The use phase reached its time limit and was stopped.`

`Test incomplete (use_timed_out); absence of findings means nothing.`

## Known advisories

Status: **UNAVAILABLE** (`not_published`).

`package is not published to the npm registry`

## Findings

No findings recorded before the test stopped; absence is inconclusive.

## Network attempts

No network attempts were observed.

## Confirmed deliveries

No requests reached the local collector.

## Observed actions by phase

| Phase | Time | Action | Target | Count | Rule IDs |
| --- | --- | --- | --- | --- | --- |
| `install` | `+0.03s` | `exec` | `/usr/local/bin/npm` | `1` | `` |
| `install` | `+0.03s` | `exec` | `/usr/local/bin/node` | `1` | `` |
| `use` | `+0.02s` | `exec` | `/usr/local/bin/node` | `1` | `` |

## Phases and completeness

| Phase | Status | Exit | Duration (s) | Trace | Parsed | Unparsed |
| --- | --- | --- | --- | --- | --- | --- |
| `install` | `completed` | `0` | `2.62` | `raw/install.trace` | `1981` | `0` |
| `use` | `timed_out` | `124` | `10.05` | `raw/use.trace` | `26` | `0` |

Completeness: `incomplete`.

## Coverage

### Tested

- `npm install of the package tarball with lifecycle scripts enabled`
- `usage script targets/usage/datefmt-demo.js`

### Not tested

- `the rest of the use phase (timed_out)`
- `functions not called by the usage script`
- `behaviour that depends on time, date, environment or inputs not present in this test`
- `behaviour after the time limits`
- `other operating systems and Node versions`

## Timing

| Sandbox (s) | Install (s) | Use (s) | Analysis (s) | Total (s) |
| --- | --- | --- | --- | --- |
| `14.43` | `2.62` | `10.05` | `0.41` | `17.89` |

## Reproducibility

| Field | Value |
| --- | --- |
| `Tarball SHA-256` | `4470645f82929b2bbe7b148a0bdab9bc78e71704b7627294b413df4c6f0a758b` |
| `Image ID` | `sha256:c632fec4f70180b236489a0bdfeb1f9d4f85ee87ca109f948808b01ed1637e2f` |
| `Node / npm / strace` | `v22.23.5 / 10.9.9 / 6.1` |
| `Policy SHA-256` | `0e9b2bb7b3d4ad430ee971c6f188512a9265ec5ee1be22f59be88ee3e8050c16` |
| `Limits` | `cpus=1.0, file_size_blocks=409600, install_timeout_s=90, memory=512m, pids_limit=256, use_timeout_s=10, watchdog_s=160` |
| `Manifest` | `manifest.json` |

## Disclaimer

`PackageScope supports a decision to investigate or reject a package. It does not certify packages as safe. A result with no rule violations means only that no rule violation was observed in this completed test of the exercised functions.`
