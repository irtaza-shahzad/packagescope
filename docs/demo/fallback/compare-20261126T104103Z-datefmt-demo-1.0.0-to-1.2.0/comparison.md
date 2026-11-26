# PackageScope comparison - `datefmt-demo` `1.0.0` to `1.2.0`

Generated: `2026-11-26T10:41:03Z`

> **Status: `conclusive`**
>
> `1.2.0 introduces 5 new use-time actions, including 3 high-severity findings; installation behaviour is unchanged.`

## Verdict change

`NO_VIOLATIONS_OBSERVED` to `REVIEW_REQUIRED`

## Added actions

| Action | Old phases | New phases | Rules |
| --- | --- | --- | --- |
| `file:read:/home/sandbox/.aws/credentials` | `` | `use` | `PS-R1, PS-R5` |
| `network:connect:203.0.113.10:80` | `` | `use` | `PS-R2, PS-R5` |
| `network:connect:collector:8080` | `` | `use` | `PS-R2, PS-R5` |
| `network:connect:dns-resolver:53` | `` | `use` | `PS-R2, PS-R5` |
| `process:exec:/usr/bin/uname` | `` | `use` | `PS-R3` |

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
| `F-001` | `high` | `PS-R1` | `use` | `/home/sandbox/.aws/credentials` | `Read of a sensitive credential file` |
| `F-003` | `high` | `PS-R4` | `use` | `collector:8080` | `Data delivered to the local collector` |
| `F-002` | `high` | `PS-R5` | `use` | `/home/sandbox/.aws/credentials` | `Sensitive read followed by network activity` |
| `F-005` | `medium` | `PS-R2` | `use` | `203.0.113.10:80` | `Network connection attempt` |
| `F-007` | `medium` | `PS-R2` | `use` | `collector:8080` | `Network connection attempt` |
| `F-006` | `medium` | `PS-R2` | `use` | `dns-resolver:53` | `Network connection attempt` |
| `F-004` | `medium` | `PS-R3` | `use` | `/usr/bin/uname` | `Unexpected program started` |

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

New: ``

## Scan reports

- Old: [scan report](<../20261126T103922Z-datefmt-demo-1.0.0-0581/report.html>)
- New: [scan report](<../20261126T104006Z-datefmt-demo-1.2.0-3d5a/report.html>)

## Disclaimer

Observed differences cover only the exercised functions and completed phases. PackageScope does not certify packages as safe.
