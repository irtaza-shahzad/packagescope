# Detection Rules, Completeness and Verdict

Contract for `packagescope.analysis.{policy,rules,delivery,verdict}`. Implemented in Phase 3
(the policy loader and observed-action aggregation already exist since Phase 2, because event
normalization needs the endpoint labels).
Rules are intentionally **simple and explainable** (proposal: "a small set of rules for
sensitive-file access, network attempts and permitted programs").

## 1. Inputs

- Events from `events.jsonl` (DATA-CONTRACTS §3), already normalized.
- Collector log `raw/collector/collector.jsonl` and the run's canary (from `manifest.json`).
- Phase windows from `raw/phases.log`.
- Policy file (section 2).

## 2. Policy file — `src/packagescope/policy/default_policy.toml`

```toml
schema_version = "1.0"

[sensitive_files]
# fnmatch-style; '*' matches any characters INCLUDING '/'. Sensitive patterns take precedence over noise.
patterns = [
  "/home/sandbox/.aws/*",
  "/home/sandbox/.ssh/*",
  "/home/sandbox/.git-credentials",
  "/home/sandbox/.netrc",
  "/home/sandbox/.docker/config.json",
  "/home/sandbox/.config/gcloud/*",
  "*/.env",
  "/etc/shadow",
]

[processes]
# Absolute exe paths exactly as passed to execve (merged-/usr: list both /bin and /usr/bin forms).
install_allowed = [
  "/usr/local/bin/npm", "/usr/local/bin/node", "/usr/bin/env",
  "/bin/sh", "/usr/bin/sh", "/bin/dash", "/usr/bin/dash",
]
use_allowed = ["/usr/local/bin/node"]

[network]
# Only AF_INET / AF_INET6 are network events. AF_UNIX (e.g. nscd) and AF_NETLINK (glibc interface probing) are ignored.
[network.endpoint_labels]
"127.0.0.11:53" = "dns-resolver:53"
# The collector IP is added at runtime from manifest.json as "<ip>:8080" -> "collector:8080".

[noise]
# File paths with these prefixes are NOT "notable" observed actions (they are still in events.jsonl).
# Calibrated on the benign baseline (datefmt-demo@1.0.0, lodash). Every addition must be justified in WORKLOG.md.
file_prefixes = [
  "/usr/", "/lib/", "/lib64/", "/bin/", "/sbin/", "/proc/", "/sys/", "/dev/",
  "/etc/ld.so", "/etc/localtime", "/etc/ssl/", "/etc/hosts", "/etc/resolv.conf",
  "/etc/nsswitch.conf", "/etc/host.conf", "/etc/gai.conf", "/etc/svc.conf", "/etc/netsvc.conf",
  "/home/sandbox/.npm/", "/home/sandbox/.npmrc", "/sandbox/project/", "/tmp/",
  "/input/", "/out/", "/opt/packagescope/",
]
```

The policy is loaded with `tomllib`. Its SHA-256 is stored in `manifest.json`. `--policy <path>`
overrides it (used by tests).

## 3. Rules

All rules run per phase over that phase's events. Findings are **deduplicated by
`(rule_id, phase, target)`**: `count` = matching events, `first_t_rel_s` = earliest, `evidence` =
up to the first 5 events, `process` = process of the first event.

| Rule | Name | Severity | Fires when | Target |
|---|---|---|---|---|
| **PS-R1** | Sensitive file access | high | A `file` event (any open/create, **successful or failed**) whose path matches `sensitive_files.patterns` | the path |
| **PS-R2** | Network attempt | medium | A `network` event (`connect`, or `sendto`/`sendmsg` carrying an address) with family `AF_INET`/`AF_INET6`, from any traced process | normalized endpoint (`collector:8080`, `dns-resolver:53`, `203.0.113.10:80`) |
| **PS-R3** | Unexpected program | medium | A **successful** `process` exec whose `exe` is not in the phase's allowlist. Failed exec attempts (PATH search ENOENT) are ignored | the exe path |
| **PS-R4** | Confirmed delivery | high | The collector logged ≥ 1 request whose timestamp falls in the phase window | `collector:8080` |
| **PS-R5** *(Should)* | Possible exfiltration chain | high | A PS-R1 event followed later, in the same phase and the **same thread group** (tgid), by a PS-R2 event | the sensitive path (endpoints listed in `extra.endpoints`) |

Details:
- **PS-R1 failed opens** count because probing for credentials is itself suspicious; the finding
  records `succeeded: true/false` per evidence item.
- **PS-R2 outcome** per evidence item: `connected` (`connect` = 0), `sent` (send with an
  address returned ≥ 0), `in_progress` (`EINPROGRESS`), `failed:<ERRNO>`. The finding summary states attempts and outcomes; it never claims delivery.
- **PS-R4** is the only rule that asserts delivery. Its finding includes: number of requests,
  methods/paths, body size, and `canary_delivered: true|false` (body contains the run's canary,
  checked after base64 decoding; also check URL-encoded and JSON-escaped forms).
- **Phase of a collector request:** `install_start ≤ ts ≤ install_end` → install; same for use;
  otherwise `unknown` (still reported, phase `unknown`). Host and containers share the Docker
  Desktop VM clock.
- **Thread groups (PS-R5):** a `clone`/`clone3` with `CLONE_THREAD` creates a thread in the
  parent's tgid; otherwise a new process (new tgid = child pid).

## 4. Phase status

| Status | Condition |
|---|---|
| `completed` | `*.exit` = 0 and trace file present and non-empty |
| `timed_out` | `*.exit` ∈ {124, 137} or host watchdog fired during this phase |
| `failed` | `*.exit` other non-zero |
| `not_run` | Requested but never started (e.g. use phase after failed install) |
| `skipped` | Not requested (`--phases`) |
| `error` | Exit file missing although phase started, trace missing/empty, or unparsed ratio ≥ 1% |

## 5. Completeness

`completeness` ∈ `complete | incomplete | partial`.

- `complete` iff every **requested** phase is `completed`, the trace unparsed ratio is < 1% for each,
  the collector reached READY and its log file exists (empty is fine — the collector creates it
  empty at startup, so a missing file means the collector was broken, not that nothing was sent),
  the harness wrote `harness_end`, and the watchdog did not fire.
- `partial` iff all requested phases are complete but some phase was `skipped`.
- otherwise `incomplete`.

`incompleteness_reasons` uses these codes (one or more):
`install_timed_out`, `install_failed`, `install_error`, `install_not_run`, `use_timed_out`,
`use_failed`, `use_error`, `use_not_run`, `use_not_run_install_failed`,
`use_not_run_no_usage_script`, `phase_skipped:<phase>`, `trace_missing:<phase>`,
`trace_unparseable:<phase>`, `collector_unavailable`, `watchdog_fired`, `harness_incomplete`.
Each code has a human-readable explanation in the report (`incompleteness_texts`). A phase that
fails for a trace reason carries both codes (e.g. `install_error` + `trace_missing:install`).
Reasons are listed per phase (install, then use), then run-level problems.

## 6. Verdict and exit code

| Findings? | Completeness | Verdict | Exit |
|---|---|---|---|
| yes | any | `REVIEW_REQUIRED` | 1 |
| no | `complete` | `NO_VIOLATIONS_OBSERVED` | 0 |
| no | `incomplete` or `partial` | `INCONCLUSIVE` | 3 |

Invariants (each has a unit test):
1. `NO_VIOLATIONS_OBSERVED` ⇒ `completeness == complete`. **A failed test is never clean.**
2. `REVIEW_REQUIRED` with `incomplete` must also show the INCONCLUSIVE banner/reasons in reports
   ("findings observed before the test stopped; the test did not finish").
3. The strings "safe", "clean", "secure" never appear as a verdict or headline.
4. Advisory data never changes the behaviour verdict (FR-ADV-04). Reports show both side by side.

Human-readable verdict texts:
- `REVIEW_REQUIRED` — "Review required: PackageScope observed behaviour that matches its security rules."
- `NO_VIOLATIONS_OBSERVED` — "No rule violations observed in this completed test. This is not a certification that the package is safe."
- `INCONCLUSIVE` — "Inconclusive: the test did not complete, so absence of findings means nothing."

## 7. Observed actions (input to comparison)

Per phase, deduplicate events into observed actions by signature
`<category>:<action>:<target>` (DATA-CONTRACTS §4). Included categories:
- all `process` exec events that succeeded;
- all `network` events (as defined in PS-R2);
- all `file` events that match a sensitive pattern;
- (Should) `file` events that are **notable** (not under a noise prefix).

Each observed action carries `rule_ids` of any findings it contributed to (empty if none, i.e.
allowed/benign activity such as `/bin/sh` running a lifecycle script).

## 8. Calibration procedure (Phase 3)

1. Scan `datefmt-demo@1.0.0` and `lodash@4.17.21` (if vendored yet) 3 times each.
2. Any finding on these benign targets is a false alarm. Investigate the evidence. Fix by
   correcting the environment (npm config) or, if the activity is inherent to npm/node and
   harmless, by adjusting the allowlist/noise list — **never by weakening sensitive patterns or
   disabling a rule**. Record the justification in WORKLOG.md.
3. Freeze the policy before Phase 7 evaluation; its hash goes into the evaluation results.
