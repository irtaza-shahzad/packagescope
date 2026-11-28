# PackageScope report - `lodash@4.17.20`

Run ID: `20261126T114245Z-lodash-4.17.20-25df`

Generated: `2026-11-26T11:43:00Z`

> **Verdict: `NO_VIOLATIONS_OBSERVED`** (`complete`)
>
> `No rule violations observed in this completed test. This is not a certification that the package is safe.`

`No rule violations observed in this completed test.`

## Known advisories

Status: **AVAILABLE** (recorded `2026-11-25T19:28:35Z`).

Source: `npm audit`; npm `10.9.2`

Counts are vulnerable packages by highest severity, copied from npm audit metadata.

| Info | Low | Moderate | High | Critical | Total |
| --- | --- | --- | --- | --- | --- |
| `0` | `0` | `0` | `1` | `0` | `1` |

| Severity | Advisory | Package | Affected range | URL |
| --- | --- | --- | --- | --- |
| `high` | `Command Injection in lodash` | `lodash` | `<4.17.21` | `https://github.com/advisories/GHSA-35jh-r3h4-6jhm` |
| `moderate` | `Regular Expression Denial of Service (ReDoS) in lodash` | `lodash` | `>=4.0.0 <4.17.21` | `https://github.com/advisories/GHSA-29mw-wpgm-hmr9` |
| `high` | ``lodash vulnerable to Code Injection via `_.template` imports key names`` | `lodash` | `>=4.0.0 <=4.17.23` | `https://github.com/advisories/GHSA-r5fr-rjxr-66jc` |
| `moderate` | ``Lodash has Prototype Pollution Vulnerability in `_.unset`, `_.omit`, and `_.pullAt` functions`` | `lodash` | `>=4.0.0 <=4.17.22` | `https://github.com/advisories/GHSA-xxjr-mmjv-4gpg` |

## Findings

No rule violations observed in this completed test.

## Network attempts

No network attempts were observed.

## Confirmed deliveries

No requests reached the local collector.

## Observed actions by phase

| Phase | Time | Action | Target | Count | Rule IDs |
| --- | --- | --- | --- | --- | --- |
| `install` | `+0.03s` | `exec` | `/usr/local/bin/npm` | `1` | `` |
| `install` | `+0.04s` | `exec` | `/usr/local/bin/node` | `1` | `` |
| `use` | `+0.04s` | `exec` | `/usr/local/bin/node` | `1` | `` |

## Phases and completeness

| Phase | Status | Exit | Duration (s) | Trace | Parsed | Unparsed |
| --- | --- | --- | --- | --- | --- | --- |
| `install` | `completed` | `0` | `9.85` | `raw/install.trace` | `5567` | `0` |
| `use` | `completed` | `0` | `0.16` | `raw/use.trace` | `26` | `0` |

Completeness: `complete`.

## Coverage

### Tested

- `npm install of the package tarball with lifecycle scripts enabled`
- `usage script targets/usage/lodash.js`

### Not tested

- `functions not called by the usage script`
- `behaviour that depends on time, date, environment or inputs not present in this test`
- `behaviour after the time limits`
- `other operating systems and Node versions`

## Timing

| Sandbox (s) | Install (s) | Use (s) | Analysis (s) | Total (s) |
| --- | --- | --- | --- | --- |
| `11.53` | `9.85` | `0.16` | `0.68` | `14.92` |

## Reproducibility

| Field | Value |
| --- | --- |
| `Tarball SHA-256` | `d2aa8c6afc3c8591765785a37d1c5acae482a8eb3ab9729ed28922692454f2e2` |
| `Image ID` | `sha256:c632fec4f70180b236489a0bdfeb1f9d4f85ee87ca109f948808b01ed1637e2f` |
| `Node / npm / strace` | `v22.23.5 / 10.9.9 / 6.1` |
| `Policy SHA-256` | `0e9b2bb7b3d4ad430ee971c6f188512a9265ec5ee1be22f59be88ee3e8050c16` |
| `Limits` | `cpus=1.0, file_size_blocks=409600, install_timeout_s=90, memory=512m, pids_limit=256, use_timeout_s=30, watchdog_s=180` |
| `Manifest` | `manifest.json` |

## Disclaimer

`PackageScope supports a decision to investigate or reject a package. It does not certify packages as safe. A result with no rule violations means only that no rule violation was observed in this completed test of the exercised functions.`
