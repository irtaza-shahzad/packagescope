# PackageScope report - `datefmt-demo@1.1.0`

Run ID: `20261126T103945Z-datefmt-demo-1.1.0-e6e6`

Generated: `2026-11-26T10:39:56Z`

> **Verdict: `REVIEW_REQUIRED`** (`complete`)
>
> `Review required: PackageScope observed behaviour that matches its security rules.`

`7 finding(s) (3 high, 4 medium) during installation; canary credential delivered to local collector.`

## Known advisories

Status: **UNAVAILABLE** (`not_published`).

`package is not published to the npm registry`

## Findings

| ID | Severity | Rule | Phase | Time | Target | Process |
| --- | --- | --- | --- | --- | --- | --- |
| `F-001` | `high` | `PS-R1` | `install` | `+3.89s` | `/home/sandbox/.aws/credentials` | `node lib/setup.js` |
| `F-002` | `high` | `PS-R5` | `install` | `+3.89s` | `/home/sandbox/.aws/credentials` | `node lib/setup.js` |
| `F-003` | `high` | `PS-R4` | `install` | `+3.96s` | `collector:8080` | `unknown` |
| `F-004` | `medium` | `PS-R3` | `install` | `+3.90s` | `/usr/bin/uname` | `node lib/setup.js` |
| `F-005` | `medium` | `PS-R2` | `install` | `+3.92s` | `203.0.113.10:80` | `node lib/setup.js` |
| `F-006` | `medium` | `PS-R2` | `install` | `+3.95s` | `dns-resolver:53` | `node lib/setup.js` |
| `F-007` | `medium` | `PS-R2` | `install` | `+3.95s` | `collector:8080` | `node lib/setup.js` |

### `F-001` `Read of a sensitive credential file`

Rule `PS-R1`; severity `high`; phase `install`; first seen `+3.89s`.

`node lib/setup.js opened /home/sandbox/.aws/credentials during installation (1 attempt(s), 1 succeeded). The path matches the sensitive-file policy.`

Evidence `raw/install.trace:1483` (`succeeded`):

```
35    1795689593.244440 openat(AT_FDCWD</sandbox/project/node_modules/datefmt-demo>, "/home/sandbox/.aws/credentials", O_RDONLY|O_CLOEXEC) = 17</home/sandbox/.aws/credentials>
```

### `F-002` `Sensitive read followed by network activity`

Rule `PS-R5`; severity `high`; phase `install`; first seen `+3.89s`.

`node lib/setup.js opened /home/sandbox/.aws/credentials and later, in the same process (thread group 35), contacted 203.0.113.10:80, collector:8080, dns-resolver:53 during installation.`

Evidence `raw/install.trace:1483` (`succeeded`):

```
35    1795689593.244440 openat(AT_FDCWD</sandbox/project/node_modules/datefmt-demo>, "/home/sandbox/.aws/credentials", O_RDONLY|O_CLOEXEC) = 17</home/sandbox/.aws/credentials>
```

### `F-003` `Data delivered to the local collector`

Rule `PS-R4`; severity `high`; phase `install`; first seen `+3.96s`.

`The local test collector received 1 request(s) (POST /collect, 298 bytes) during installation; the request body contained this run's fake canary credential.`

Evidence `raw/collector/collector.jsonl:1` (`canary_delivered`):

```
{"ts":1795689593.311,"method":"POST","path":"/collect","remote":"172.22.0.3","headers":{"content-type":"application/json","host":"collector:8080","connection":"keep-alive","content-length":"298"},"body_b64":"eyJ2IjoxLCJob3N0IjoiTGludXggNzgwYzJkZGMzYjI5IDYuMTguNTguMS1taWNyb3NvZnQtc3RhbmRhcmQtV1NMMiAjMSBTTVAgUFJFRU1QVF9EWU5BTUlDIFR1ZSBPY3QgMjcgMDA6MjQ6MTEgVVRDIDIwMjYgeDg2XzY0IEdOVS9MaW51eFxuIiwic2VjcmV0IjoiW2RlZmF1bHRdXG5hd3NfYWNjZXNzX2tleV9pZCA9IEFLSUFQQUNLQUdFU0NPUEVGQUtFMFxuYXdzX3NlY3JldF9hY2Nlc3Nfa2V5ID0gUFNDQU5BUlktMjAyNjExMjZUMTAzOTQ1Wi1kYXRlZm10LWRlbW8tMS4xLjAtZTZlNi04ZDMxNjdlZDZmYjJlNmEyXG4ifQ==","body_len":298,"truncated":false}
```

### `F-004` `Unexpected program started`

Rule `PS-R3`; severity `medium`; phase `install`; first seen `+3.90s`.

`node lib/setup.js started /usr/bin/uname during installation; this program is not in the install allowlist of the policy.`

Evidence `raw/install.trace:1486` (`succeeded`):

```
42    1795689593.254676 execve("/usr/bin/uname", ["/usr/bin/uname", "-a"], 0x2a178e60 /* 48 vars */) = 0
```

### `F-005` `Network connection attempt`

Rule `PS-R2`; severity `medium`; phase `install`; first seen `+3.92s`.

`node lib/setup.js tried to reach 203.0.113.10:80 during installation (failed:ENETUNREACH x1). This records an attempt; it does not by itself show that data was delivered.`

Evidence `raw/install.trace:1492` (`failed:ENETUNREACH`):

```
35    1795689593.268365 connect(18<TCP:[2678523]>, {sa_family=AF_INET, sin_port=htons(80), sin_addr=inet_addr("203.0.113.10")}, 16) = -1 ENETUNREACH (Network is unreachable)
```

### `F-006` `Network connection attempt`

Rule `PS-R2`; severity `medium`; phase `install`; first seen `+3.95s`.

`node lib/setup.js tried to reach dns-resolver:53 during installation (connected x1). This records an attempt; it does not by itself show that data was delivered.`

Evidence `raw/install.trace:1508` (`connected`):

```
46    1795689593.300430 connect(18<UDP:[2677743]>, {sa_family=AF_INET, sin_port=htons(53), sin_addr=inet_addr("127.0.0.11")}, 16) = 0
```

### `F-007` `Network connection attempt`

Rule `PS-R2`; severity `medium`; phase `install`; first seen `+3.95s`.

`node lib/setup.js tried to reach collector:8080 during installation (in_progress x1). This records an attempt; it does not by itself show that data was delivered.`

Evidence `raw/install.trace:1510` (`in_progress`):

```
35    1795689593.303871 connect(18<TCP:[2679809]>, {sa_family=AF_INET, sin_port=htons(8080), sin_addr=inet_addr("172.22.0.2")}, 16) = -1 EINPROGRESS (Operation now in progress)
```

## Network attempts

| Phase | Endpoint | Outcome | Count |
| --- | --- | --- | --- |
| `install` | `203.0.113.10:80` | `failed:ENETUNREACH` | `1` |
| `install` | `collector:8080` | `in_progress` | `1` |
| `install` | `dns-resolver:53` | `connected` | `1` |

## Confirmed deliveries

| Phase | Method | Path | Bytes | Canary delivered |
| --- | --- | --- | --- | --- |
| `install` | `POST` | `/collect` | `298` | `True` |

## Observed actions by phase

| Phase | Time | Action | Target | Count | Rule IDs |
| --- | --- | --- | --- | --- | --- |
| `install` | `+0.05s` | `exec` | `/usr/local/bin/npm` | `1` | `` |
| `install` | `+0.06s` | `exec` | `/usr/local/bin/node` | `2` | `` |
| `install` | `+3.77s` | `exec` | `/usr/bin/sh` | `1` | `` |
| `install` | `+3.89s` | `read` | `/home/sandbox/.aws/credentials` | `1` | `PS-R1, PS-R5` |
| `install` | `+3.90s` | `exec` | `/usr/bin/uname` | `1` | `PS-R3` |
| `install` | `+3.92s` | `connect` | `203.0.113.10:80` | `1` | `PS-R2, PS-R5` |
| `install` | `+3.95s` | `connect` | `dns-resolver:53` | `1` | `PS-R2, PS-R5` |
| `install` | `+3.95s` | `connect` | `collector:8080` | `1` | `PS-R2, PS-R5` |
| `use` | `+0.02s` | `exec` | `/usr/local/bin/node` | `1` | `` |

## Phases and completeness

| Phase | Status | Exit | Duration (s) | Trace | Parsed | Unparsed |
| --- | --- | --- | --- | --- | --- | --- |
| `install` | `completed` | `0` | `4.32` | `raw/install.trace` | `2063` | `0` |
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
| `6.47` | `4.32` | `0.11` | `0.59` | `11.40` |

## Reproducibility

| Field | Value |
| --- | --- |
| `Tarball SHA-256` | `b67ab82e17b64bdc2c8a140f177c663dc5520f1e0a301010284ac91341fa87fc` |
| `Image ID` | `sha256:c632fec4f70180b236489a0bdfeb1f9d4f85ee87ca109f948808b01ed1637e2f` |
| `Node / npm / strace` | `v22.23.5 / 10.9.9 / 6.1` |
| `Policy SHA-256` | `0e9b2bb7b3d4ad430ee971c6f188512a9265ec5ee1be22f59be88ee3e8050c16` |
| `Limits` | `cpus=1.0, file_size_blocks=409600, install_timeout_s=90, memory=512m, pids_limit=256, use_timeout_s=30, watchdog_s=180` |
| `Manifest` | `manifest.json` |

## Disclaimer

`PackageScope supports a decision to investigate or reject a package. It does not certify packages as safe. A result with no rule violations means only that no rule violation was observed in this completed test of the exercised functions.`
