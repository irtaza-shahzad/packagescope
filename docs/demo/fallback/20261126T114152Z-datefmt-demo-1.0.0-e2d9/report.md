# PackageScope report - `datefmt-demo@1.0.0`

Run ID: `20261126T114152Z-datefmt-demo-1.0.0-e2d9`

Generated: `2026-11-26T11:42:04Z`

> **Verdict: `NO_VIOLATIONS_OBSERVED`** (`complete`)
>
> `No rule violations observed in this completed test. This is not a certification that the package is safe.`

`No rule violations observed in this completed test.`

## Known advisories

Status: **UNAVAILABLE** (`not_published`).

`package is not published to the npm registry`

## Findings

No rule violations observed in this completed test.

## Network attempts

No network attempts were observed.

## Confirmed deliveries

No requests reached the local collector.

## Observed actions by phase

| Phase | Time | Action | Target | Count | Rule IDs |
| --- | --- | --- | --- | --- | --- |
| `install` | `+0.06s` | `exec` | `/usr/local/bin/npm` | `1` | `` |
| `install` | `+0.08s` | `exec` | `/usr/local/bin/node` | `1` | `` |
| `use` | `+0.02s` | `exec` | `/usr/local/bin/node` | `1` | `` |

## Phases and completeness

| Phase | Status | Exit | Duration (s) | Trace | Parsed | Unparsed |
| --- | --- | --- | --- | --- | --- | --- |
| `install` | `completed` | `0` | `3.81` | `raw/install.trace` | `1979` | `0` |
| `use` | `completed` | `0` | `0.11` | `raw/use.trace` | `26` | `0` |

Completeness: `complete`.

## Coverage

### Tested

- `npm install of the package tarball with lifecycle scripts enabled`
- `usage script targets/usage/datefmt-demo.js`

### Not tested

- `functions not called by the usage script`
- `behaviour that depends on time, date, environment or inputs not present in this test`
- `behaviour after the time limits`
- `other operating systems and Node versions`

## Timing

| Sandbox (s) | Install (s) | Use (s) | Analysis (s) | Total (s) |
| --- | --- | --- | --- | --- |
| `6.31` | `3.81` | `0.11` | `0.42` | `12.08` |

## Reproducibility

| Field | Value |
| --- | --- |
| `Tarball SHA-256` | `266d6cfeee7aba7b22e3fb096f51f254edfdf638083d2aebb4c6765a2858a2f6` |
| `Image ID` | `sha256:c632fec4f70180b236489a0bdfeb1f9d4f85ee87ca109f948808b01ed1637e2f` |
| `Node / npm / strace` | `v22.23.5 / 10.9.9 / 6.1` |
| `Policy SHA-256` | `0e9b2bb7b3d4ad430ee971c6f188512a9265ec5ee1be22f59be88ee3e8050c16` |
| `Limits` | `cpus=1.0, file_size_blocks=409600, install_timeout_s=90, memory=512m, pids_limit=256, use_timeout_s=30, watchdog_s=180` |
| `Manifest` | `manifest.json` |

## Disclaimer

`PackageScope supports a decision to investigate or reject a package. It does not certify packages as safe. A result with no rule violations means only that no rule violation was observed in this completed test of the exercised functions.`
