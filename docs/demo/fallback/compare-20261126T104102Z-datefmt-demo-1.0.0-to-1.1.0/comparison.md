# PackageScope comparison - `datefmt-demo` `1.0.0` to `1.1.0`

Generated: `2026-11-26T10:41:02Z`

> **Status: `conclusive`**
>
> `1.1.0 introduces 6 new install-time actions, including 3 high-severity findings.`

## Verdict change

`NO_VIOLATIONS_OBSERVED` to `REVIEW_REQUIRED`

## Added actions

| Action | Old phases | New phases | Rules |
| --- | --- | --- | --- |
| `file:read:/home/sandbox/.aws/credentials` | `` | `install` | `PS-R1, PS-R5` |
| `network:connect:203.0.113.10:80` | `` | `install` | `PS-R2, PS-R5` |
| `network:connect:collector:8080` | `` | `install` | `PS-R2, PS-R5` |
| `network:connect:dns-resolver:53` | `` | `install` | `PS-R2, PS-R5` |
| `process:exec:/usr/bin/sh` | `` | `install` | `` |
| `process:exec:/usr/bin/uname` | `` | `install` | `PS-R3` |

## Phase-changed actions

None observed.

## Removed actions

None observed.

## Not observed because the new run was incomplete

None observed.

## Findings delta

### New

| ID | Severity | Rule | Phase | Target | Title |
| --- | --- | --- | --- | --- | --- |
| `F-001` | `high` | `PS-R1` | `install` | `/home/sandbox/.aws/credentials` | `Read of a sensitive credential file` |
| `F-003` | `high` | `PS-R4` | `install` | `collector:8080` | `Data delivered to the local collector` |
| `F-002` | `high` | `PS-R5` | `install` | `/home/sandbox/.aws/credentials` | `Sensitive read followed by network activity` |
| `F-005` | `medium` | `PS-R2` | `install` | `203.0.113.10:80` | `Network connection attempt` |
| `F-007` | `medium` | `PS-R2` | `install` | `collector:8080` | `Network connection attempt` |
| `F-006` | `medium` | `PS-R2` | `install` | `dns-resolver:53` | `Network connection attempt` |
| `F-004` | `medium` | `PS-R3` | `install` | `/usr/bin/uname` | `Unexpected program started` |

### Resolved

None.

### Persisting

None.

### Not observed because the new run was incomplete

None.

## Advisory delta

| Side | Status | Counts |
| --- | --- | --- |
| `Old` | `unavailable` | `None` |
| `New` | `unavailable` | `None` |

### New advisories

None recorded.

### Resolved advisories

None recorded.

## Lifecycle scripts

Old: ``

New: `postinstall`

## Scan reports

- Old: [scan report](<../20261126T103922Z-datefmt-demo-1.0.0-0581/report.html>)
- New: [scan report](<../20261126T103945Z-datefmt-demo-1.1.0-e6e6/report.html>)

## Disclaimer

Observed differences cover only the exercised functions and completed phases. PackageScope does not certify packages as safe.
