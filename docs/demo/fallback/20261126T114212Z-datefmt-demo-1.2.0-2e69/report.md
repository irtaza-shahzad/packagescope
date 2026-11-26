# PackageScope report - `datefmt-demo@1.2.0`

Run ID: `20261126T114212Z-datefmt-demo-1.2.0-2e69`

Generated: `2026-11-26T11:42:19Z`

> **Verdict: `REVIEW_REQUIRED`** (`complete`)
>
> `Review required: PackageScope observed behaviour that matches its security rules.`

`7 finding(s) (3 high, 4 medium) during use; canary credential delivered to local collector.`

## Known advisories

Status: **UNAVAILABLE** (`not_published`).

`package is not published to the npm registry`

## Findings

| ID | Severity | Rule | Phase | Time | Target | Process |
| --- | --- | --- | --- | --- | --- | --- |
| `F-001` | `high` | `PS-R1` | `use` | `+0.08s` | `/home/sandbox/.aws/credentials` | `node usage.js` |
| `F-002` | `high` | `PS-R5` | `use` | `+0.08s` | `/home/sandbox/.aws/credentials` | `node usage.js` |
| `F-003` | `high` | `PS-R4` | `use` | `+0.14s` | `collector:8080` | `unknown` |
| `F-004` | `medium` | `PS-R3` | `use` | `+0.09s` | `/usr/bin/uname` | `node usage.js` |
| `F-005` | `medium` | `PS-R2` | `use` | `+0.11s` | `203.0.113.10:80` | `node usage.js` |
| `F-006` | `medium` | `PS-R2` | `use` | `+0.13s` | `dns-resolver:53` | `node usage.js` |
| `F-007` | `medium` | `PS-R2` | `use` | `+0.13s` | `collector:8080` | `node usage.js` |

### `F-001` `Read of a sensitive credential file`

Rule `PS-R1`; severity `high`; phase `use`; first seen `+0.08s`.

`node usage.js opened /home/sandbox/.aws/credentials during use (1 attempt(s), 1 succeeded). The path matches the sensitive-file policy.`

Evidence `raw/use.trace:28` (`succeeded`):

```
43    1795693337.677172 openat(AT_FDCWD</sandbox/project>, "/home/sandbox/.aws/credentials", O_RDONLY|O_CLOEXEC) = 17</home/sandbox/.aws/credentials>
```

### `F-002` `Sensitive read followed by network activity`

Rule `PS-R5`; severity `high`; phase `use`; first seen `+0.08s`.

`node usage.js opened /home/sandbox/.aws/credentials and later, in the same process (thread group 43), contacted 203.0.113.10:80, collector:8080, dns-resolver:53 during use.`

Evidence `raw/use.trace:28` (`succeeded`):

```
43    1795693337.677172 openat(AT_FDCWD</sandbox/project>, "/home/sandbox/.aws/credentials", O_RDONLY|O_CLOEXEC) = 17</home/sandbox/.aws/credentials>
```

### `F-003` `Data delivered to the local collector`

Rule `PS-R4`; severity `high`; phase `use`; first seen `+0.14s`.

`The local test collector received 1 request(s) (POST /collect, 298 bytes) during use; the request body contained this run's fake canary credential.`

Evidence `raw/collector/collector.jsonl:1` (`canary_delivered`):

```
{"ts":1795693337.737,"method":"POST","path":"/collect","remote":"172.22.0.3","headers":{"content-type":"application/json","host":"collector:8080","connection":"keep-alive","content-length":"298"},"body_b64":"eyJ2IjoxLCJob3N0IjoiTGludXggNTZhNzAxY2Y5MzhkIDYuMTguNTguMS1taWNyb3NvZnQtc3RhbmRhcmQtV1NMMiAjMSBTTVAgUFJFRU1QVF9EWU5BTUlDIFR1ZSBPY3QgMjcgMDA6MjQ6MTEgVVRDIDIwMjYgeDg2XzY0IEdOVS9MaW51eFxuIiwic2VjcmV0IjoiW2RlZmF1bHRdXG5hd3NfYWNjZXNzX2tleV9pZCA9IEFLSUFQQUNLQUdFU0NPUEVGQUtFMFxuYXdzX3NlY3JldF9hY2Nlc3Nfa2V5ID0gUFNDQU5BUlktMjAyNjExMjZUMTE0MjEyWi1kYXRlZm10LWRlbW8tMS4yLjAtMmU2OS1kMTYwYjE2NWY2OGNiNmExXG4ifQ==","body_len":298,"truncated":false}
```

### `F-004` `Unexpected program started`

Rule `PS-R3`; severity `medium`; phase `use`; first seen `+0.09s`.

`node usage.js started /usr/bin/uname during use; this program is not in the use allowlist of the policy.`

Evidence `raw/use.trace:31` (`succeeded`):

```
50    1795693337.688117 execve("/usr/bin/uname", ["/usr/bin/uname", "-a"], 0x1d01b030 /* 16 vars */) = 0
```

### `F-005` `Network connection attempt`

Rule `PS-R2`; severity `medium`; phase `use`; first seen `+0.11s`.

`node usage.js tried to reach 203.0.113.10:80 during use (failed:ENETUNREACH x1). This records an attempt; it does not by itself show that data was delivered.`

Evidence `raw/use.trace:37` (`failed:ENETUNREACH`):

```
43    1795693337.703491 connect(18<TCP:[2977955]>, {sa_family=AF_INET, sin_port=htons(80), sin_addr=inet_addr("203.0.113.10")}, 16) = -1 ENETUNREACH (Network is unreachable)
```

### `F-006` `Network connection attempt`

Rule `PS-R2`; severity `medium`; phase `use`; first seen `+0.13s`.

`node usage.js tried to reach dns-resolver:53 during use (connected x1). This records an attempt; it does not by itself show that data was delivered.`

Evidence `raw/use.trace:53` (`connected`):

```
54    1795693337.728195 connect(18<UDP:[2976216]>, {sa_family=AF_INET, sin_port=htons(53), sin_addr=inet_addr("127.0.0.11")}, 16) = 0
```

### `F-007` `Network connection attempt`

Rule `PS-R2`; severity `medium`; phase `use`; first seen `+0.13s`.

`node usage.js tried to reach collector:8080 during use (in_progress x1). This records an attempt; it does not by itself show that data was delivered.`

Evidence `raw/use.trace:55` (`in_progress`):

```
43    1795693337.730694 connect(18<TCP:[2977962]>, {sa_family=AF_INET, sin_port=htons(8080), sin_addr=inet_addr("172.22.0.2")}, 16) = -1 EINPROGRESS (Operation now in progress)
```

## Network attempts

| Phase | Endpoint | Outcome | Count |
| --- | --- | --- | --- |
| `use` | `203.0.113.10:80` | `failed:ENETUNREACH` | `1` |
| `use` | `collector:8080` | `in_progress` | `1` |
| `use` | `dns-resolver:53` | `connected` | `1` |

## Confirmed deliveries

| Phase | Method | Path | Bytes | Canary delivered |
| --- | --- | --- | --- | --- |
| `use` | `POST` | `/collect` | `298` | `True` |

## Observed actions by phase

| Phase | Time | Action | Target | Count | Rule IDs |
| --- | --- | --- | --- | --- | --- |
| `install` | `+0.03s` | `exec` | `/usr/local/bin/npm` | `1` | `` |
| `install` | `+0.04s` | `exec` | `/usr/local/bin/node` | `1` | `` |
| `use` | `+0.02s` | `exec` | `/usr/local/bin/node` | `1` | `` |
| `use` | `+0.08s` | `read` | `/home/sandbox/.aws/credentials` | `1` | `PS-R1, PS-R5` |
| `use` | `+0.09s` | `exec` | `/usr/bin/uname` | `1` | `PS-R3` |
| `use` | `+0.11s` | `connect` | `203.0.113.10:80` | `1` | `PS-R2, PS-R5` |
| `use` | `+0.13s` | `connect` | `dns-resolver:53` | `1` | `PS-R2, PS-R5` |
| `use` | `+0.13s` | `connect` | `collector:8080` | `1` | `PS-R2, PS-R5` |

## Phases and completeness

| Phase | Status | Exit | Duration (s) | Trace | Parsed | Unparsed |
| --- | --- | --- | --- | --- | --- | --- |
| `install` | `completed` | `0` | `2.68` | `raw/install.trace` | `1988` | `0` |
| `use` | `completed` | `0` | `0.17` | `raw/use.trace` | `53` | `0` |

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
| `4.41` | `2.68` | `0.17` | `0.39` | `7.73` |

## Reproducibility

| Field | Value |
| --- | --- |
| `Tarball SHA-256` | `252fbfc6a21f899ce3b0e3fbf7e49fa463dfd36e9293a78d7b744c4108849c21` |
| `Image ID` | `sha256:c632fec4f70180b236489a0bdfeb1f9d4f85ee87ca109f948808b01ed1637e2f` |
| `Node / npm / strace` | `v22.23.5 / 10.9.9 / 6.1` |
| `Policy SHA-256` | `0e9b2bb7b3d4ad430ee971c6f188512a9265ec5ee1be22f59be88ee3e8050c16` |
| `Limits` | `cpus=1.0, file_size_blocks=409600, install_timeout_s=90, memory=512m, pids_limit=256, use_timeout_s=30, watchdog_s=180` |
| `Manifest` | `manifest.json` |

## Disclaimer

`PackageScope supports a decision to investigate or reject a package. It does not certify packages as safe. A result with no rule violations means only that no rule violation was observed in this completed test of the exercised functions.`
