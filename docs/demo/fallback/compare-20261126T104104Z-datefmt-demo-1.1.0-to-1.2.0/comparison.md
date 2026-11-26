# PackageScope comparison - `datefmt-demo` `1.1.0` to `1.2.0`

Generated: `2026-11-26T10:41:04Z`

> **Status: `conclusive`**
>
> `5 actions moved from installation to use; 1 action no longer observed.`

## Verdict change

`REVIEW_REQUIRED` to `REVIEW_REQUIRED`

## Added actions

None observed.

## Phase-changed actions

| Action | Old phases | New phases | Rules |
| --- | --- | --- | --- |
| `file:read:/home/sandbox/.aws/credentials` | `install` | `use` | `PS-R1, PS-R5` |
| `network:connect:203.0.113.10:80` | `install` | `use` | `PS-R2, PS-R5` |
| `network:connect:collector:8080` | `install` | `use` | `PS-R2, PS-R5` |
| `network:connect:dns-resolver:53` | `install` | `use` | `PS-R2, PS-R5` |
| `process:exec:/usr/bin/uname` | `install` | `use` | `PS-R3` |

## Removed actions

| Action | Old phases | New phases | Rules |
| --- | --- | --- | --- |
| `process:exec:/usr/bin/sh` | `install` | `` | `` |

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

| ID | Severity | Rule | Phase | Target | Title |
| --- | --- | --- | --- | --- | --- |
| `F-001` | `high` | `PS-R1` | `install` | `/home/sandbox/.aws/credentials` | `Read of a sensitive credential file` |
| `F-003` | `high` | `PS-R4` | `install` | `collector:8080` | `Data delivered to the local collector` |
| `F-002` | `high` | `PS-R5` | `install` | `/home/sandbox/.aws/credentials` | `Sensitive read followed by network activity` |
| `F-005` | `medium` | `PS-R2` | `install` | `203.0.113.10:80` | `Network connection attempt` |
| `F-007` | `medium` | `PS-R2` | `install` | `collector:8080` | `Network connection attempt` |
| `F-006` | `medium` | `PS-R2` | `install` | `dns-resolver:53` | `Network connection attempt` |
| `F-004` | `medium` | `PS-R3` | `install` | `/usr/bin/uname` | `Unexpected program started` |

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

Old: `postinstall`

New: ``

## Scan reports

- Old: [scan report](<../20261126T103945Z-datefmt-demo-1.1.0-e6e6/report.html>)
- New: [scan report](<../20261126T104006Z-datefmt-demo-1.2.0-3d5a/report.html>)

## Disclaimer

Observed differences cover only the exercised functions and completed phases. PackageScope does not certify packages as safe.
