# Data Contracts

All JSON files PackageScope reads or writes. Every top-level document has `schema_version`
(currently `"1.0"`). Writers use `json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)`;
JSONL files use one compact object per line. Times: `*_at` fields are ISO-8601 UTC strings
(`2026-11-25T10:15:00Z`); `ts` fields are epoch seconds (float); `t_rel_s` is seconds since the
phase start (float, 4 decimals). Paths inside documents are **relative to the run directory** or to
the repository root, always with forward slashes.

JSON Schemas (Should, Phase 6) live in `schemas/` and mirror this document. If this document and a
schema disagree, fix both in the same commit.

---

## 1. Catalog — `targets/catalog.json` (hand-written) and `targets/catalog.lock.json` (generated)

```json
{
  "schema_version": "1.0",
  "packages": [
    {
      "name": "datefmt-demo",
      "kind": "controlled",
      "registry": false,
      "description": "Controlled date-formatting test package with benign and malicious versions",
      "usage_script": "targets/usage/datefmt-demo.js",
      "versions": {
        "1.0.0": {"source": "targets/controlled/datefmt-demo/1.0.0", "tarball": "targets/dist/datefmt-demo-1.0.0.tgz", "scenario": "S1", "notes": "Benign baseline"},
        "1.1.0": {"source": "targets/controlled/datefmt-demo/1.1.0", "tarball": "targets/dist/datefmt-demo-1.1.0.tgz", "scenario": "S2", "notes": "Install-time payload (postinstall)"},
        "1.2.0": {"source": "targets/controlled/datefmt-demo/1.2.0", "tarball": "targets/dist/datefmt-demo-1.2.0.tgz", "scenario": "S3", "notes": "Use-time payload (on first format() call)"},
        "1.3.0": {"source": "targets/controlled/datefmt-demo/1.3.0", "tarball": "targets/dist/datefmt-demo-1.3.0.tgz", "scenario": "S4", "notes": "Hangs when used -> incomplete run"}
      }
    },
    {
      "name": "lodash",
      "kind": "real",
      "registry": true,
      "description": "Popular utility library; 4.17.20 has published advisories",
      "usage_script": "targets/usage/lodash.js",
      "versions": {
        "4.17.20": {"tarball": "targets/vendor/lodash-4.17.20.tgz", "advisory": "targets/advisories/lodash@4.17.20.json"},
        "4.17.21": {"tarball": "targets/vendor/lodash-4.17.21.tgz", "advisory": "targets/advisories/lodash@4.17.21.json"}
      }
    }
  ]
}
```

`catalog.lock.json` (written by `prep`):
```json
{"schema_version": "1.0", "generated_at": "2026-11-25T12:00:00Z",
 "tarballs": {"datefmt-demo@1.0.0": {"path": "targets/dist/datefmt-demo-1.0.0.tgz", "sha256": "..."},
              "lodash@4.17.20": {"path": "targets/vendor/lodash-4.17.20.tgz", "sha256": "..."}}}
```
Scans refuse to run (exit 4) if the tarball's SHA-256 differs from the lock file.

## 2. Run manifest — `runs/<run_id>/manifest.json`

```json
{
  "schema_version": "1.0",
  "run_id": "20261125T101500Z-datefmt-demo-1.1.0-a3f9",
  "repeat_index": 1,
  "tool": {"name": "PackageScope", "version": "0.3.0", "git_commit": "abc1234"},
  "package": {"name": "datefmt-demo", "version": "1.1.0", "kind": "controlled",
              "tarball": "targets/dist/datefmt-demo-1.1.0.tgz", "sha256": "..."},
  "usage_script": {"path": "targets/usage/datefmt-demo.js", "sha256": "..."},
  "phases_requested": ["install", "use"],
  "environment": {
    "image": "packagescope-sandbox:latest", "image_id": "sha256:...",
    "node_version": "v22.x.x", "npm_version": "10.x.x", "strace_version": "6.1",
    "docker_version": "29.5.3", "host_os": "Windows-10-10.0.19045-SP0", "python_version": "3.13.5"
  },
  "limits": {"install_timeout_s": 90, "use_timeout_s": 30, "watchdog_s": 180,
             "memory": "512m", "cpus": 1.0, "pids_limit": 256, "file_size_blocks": 409600},
  "network": {"name": "packagescope-net", "internal": true, "collector_ip": "172.19.0.2", "collector_ready": true},
  "docker_run_args": ["run", "--rm", "..."],
  "policy": {"path": "src/packagescope/policy/default_policy.toml", "sha256": "..."},
  "canary": "PSCANARY-20261125T101500Z-datefmt-demo-1.1.0-a3f9-1f2e3d4c5b6a7980",
  "started_at": "2026-11-25T10:15:00Z",
  "finished_at": "2026-11-25T10:15:21Z",
  "sandbox_exit_code": 0,
  "sandbox_s": 9.4,
  "watchdog_fired": false
}
```
The canary is fake and per run; recording it is intentional (it proves delivery).
`usage_script` is `null` when the package has no usage script. `policy` is the policy file used
for normalization and rules (path relative to the repository root when it lies inside it, else
absolute) and its SHA-256; it has been filled since Phase 2. `collector_ready: false` means the collector never reported READY (R-12);
analysis must then treat delivery evidence as unavailable. `sandbox_exit_code` is the `docker run`
exit code (`null` if the watchdog fired); `sandbox_s` is the wall-clock time of the sandbox
container. The runner also writes `sandbox.log` (docker run stdout/stderr) next to the manifest.
`node/npm/strace` versions are captured once per image (`docker run --rm --entrypoint sh image -c
"node -v; npm -v; strace -V"`) and cached by image ID.

## 3. Event — `runs/<run_id>/events.jsonl` (one per line)

```json
{
  "id": "install-000412",
  "phase": "install",
  "category": "file",
  "action": "read",
  "syscall": "openat",
  "ts": 1764065701.123456,
  "t_rel_s": 1.2345,
  "pid": 231,
  "tgid": 231,
  "process": {"pid": 231, "exe": "/usr/local/bin/node", "argv": ["node", "lib/setup.js"]},
  "target": "/home/sandbox/.aws/credentials",
  "signature": "file:read:/home/sandbox/.aws/credentials",
  "success": true,
  "retval": "23",
  "errno": null,
  "details": {"flags": ["O_RDONLY", "O_CLOEXEC"]},
  "evidence": {"file": "raw/install.trace", "line": 412,
               "raw": "231 1764065701.123456 openat(AT_FDCWD, \"/home/sandbox/.aws/credentials\", O_RDONLY|O_CLOEXEC) = 23</home/sandbox/.aws/credentials>"}
}
```

| Field | Values |
|---|---|
| `category` | `file`, `process`, `network` |
| `action` | file: `read` (no write flags), `write` (`O_WRONLY`/`O_RDWR`/`O_APPEND`/`O_TRUNC`), `create` (`O_CREAT` or `creat`); process: `exec`; network: `connect`, `send` |
| `target` | file: absolute, normalized path (`//` collapsed, `.`/`..` resolved lexically, run_id and canary replaced by `<run>`); a relative path is joined to the directory strace printed for the dirfd (`-yy` shows `AT_FDCWD</cwd>`), else kept as-is; process: exe path as passed to `execve`; network: normalized endpoint `label:port` or `ip:port` (IPv6 as `[addr]:port`, IPv4-mapped IPv6 shown as IPv4) |
| `details` | file: `flags`, plus `relative: true`, `requested` (path as passed) and `cwd` (when known) for relative paths; process: `argv`, `envp_count`; network: `family`, `address`, `port`, `protocol` (`tcp`/`udp`/`unknown` from `-yy`), `outcome` (`connected`/`sent` for a successful `connect`/send, `in_progress`, `failed:<ERRNO>`) |
| `process` | The program the pid was running **before** the call, so an `exec` event names the program that launched the new one (e.g. `/usr/bin/uname` exec'd by `node lib/setup.js`). `exe: null` before the trace root's first exec |
| `success` / `retval` / `errno` | `success` = return value ≥ 0. `retval` is the raw strace value (`"-1"`, `"17"`, `"?"`), or `null` if the call never returned in the trace (process killed or trace cut) |
| `evidence.raw` | For resumed calls: start line + `" ... "` + resumed line; `evidence.line` = start line |

Syscalls that are not events (`clone*`, `fork`, `vfork`, signals, exits) feed only the process tree.
`connect`/`sendto`/`sendmsg` are events only when they carry an `AF_INET`/`AF_INET6` address (a
`sendto` on an already-connected socket has `NULL` and is covered by its `connect`).

### 3a. Parse statistics — `runs/<run_id>/parse_stats.json`

```json
{"schema_version": "1.0",
 "phases": {"install": {"lines": 2086, "parsed": 2058, "ignored": 28, "unparsed": 0,
                        "unparsed_ratio": 0.0, "unparsed_samples": []}}}
```
One entry per phase that left a trace. `lines` counts non-empty lines; `ignored` = signal and
exit lines; `unparsed` includes truncated/garbled lines and `<... resumed>` lines without a
matching start; `unparsed_samples` holds up to 5 `"<line>: <text>"` strings. The scan report embeds
the same object as `phases[].parse`.

## 4. Observed action

```json
{"signature": "network:connect:collector:8080", "category": "network", "action": "connect",
 "target": "collector:8080", "phase": "install", "count": 2, "first_t_rel_s": 1.4012,
 "success_count": 1, "processes": ["node lib/setup.js"], "rule_ids": ["PS-R2"],
 "event_ids": ["install-000500", "install-000507"]}
```
`signature` excludes the phase (phase is a separate field) so comparisons can detect phase changes.

## 5. Finding

```json
{
  "id": "F-001",
  "rule_id": "PS-R1",
  "rule_name": "Sensitive file access",
  "severity": "high",
  "phase": "install",
  "title": "Read of a sensitive credential file",
  "description": "A process opened /home/sandbox/.aws/credentials, which matches the sensitive-file policy.",
  "target": "/home/sandbox/.aws/credentials",
  "process": {"pid": 231, "exe": "/usr/local/bin/node", "argv": ["node", "lib/setup.js"]},
  "first_t_rel_s": 1.2345,
  "count": 1,
  "event_ids": ["install-000412"],
  "evidence": [{"file": "raw/install.trace", "line": 412, "raw": "...", "outcome": "succeeded"}],
  "extra": {}
}
```
- IDs `F-001`… are assigned after sorting findings by (severity desc, phase order install→use→unknown, first_t_rel_s, rule_id, target).
- PS-R4 `extra`: `{"requests": 1, "canary_delivered": true, "methods": ["POST"], "paths": ["/collect"], "bytes": 87}`; its evidence cites `raw/collector/collector.jsonl` line numbers.
- PS-R2 `extra`: `{"outcomes": {"connected": 1, "failed:ENETUNREACH": 2}}` (only outcomes that occurred).
- PS-R1 `extra`: `{"actions": ["read"], "succeeded": 1}` (distinct event actions; number of successful opens).
- PS-R3 `extra`: `{"argv": ["uname", "-a"]}` (argv of the first exec).
- PS-R5 `extra`: `{"endpoints": ["203.0.113.10:80"], "tgid": 32, "network_event_ids": ["install-000530"]}`.
- Evidence items carry `file`, `line`, `raw`, `outcome` and (for trace evidence) `event_id`.
  `outcome` is `succeeded`/`failed` (PS-R1, PS-R3, PS-R5), the PS-R2 outcome, or
  `canary_delivered`/`received` (PS-R4).

## 6. Advisory summary (embedded in reports)

```json
{
  "status": "available",
  "reason": null,
  "source": "npm audit",
  "raw_file": "targets/advisories/lodash@4.17.20.json",
  "recorded_at": "2026-11-26T09:00:00Z",
  "npm_version": "10.9.2",
  "counts": {"info": 0, "low": 0, "moderate": 0, "high": 1, "critical": 0, "total": 1},
  "advisories": [
    {"source_id": 1106913, "ghsa": "GHSA-35jh-r3h4-6jhm", "url": "https://github.com/advisories/GHSA-35jh-r3h4-6jhm",
     "title": "Command Injection in lodash", "severity": "high", "range": "<4.17.21", "package": "lodash"}
  ],
  "counts_semantics": "package-level counts copied from npm audit metadata.vulnerabilities"
}
```
- `counts` is copied **verbatim** from `metadata.vulnerabilities` of the npm audit v2 report. npm
  counts **vulnerable packages by their highest severity**, not advisories; the advisory list is
  separate (deduplicated `via` objects with `source`). The example values above are illustrative —
  real values come from the recorded file.
- When npm omits `via.ghsa`, the summarizer derives a GHSA ID only from an advisory URL ending in
  `GHSA-...`; otherwise `ghsa` is `null`. A string `via` reference is not an advisory item.
- Unavailable: `{"status": "unavailable", "reason": "<code>", "reason_text": "...", "counts": null, "advisories": []}`
  with `reason` ∈ `not_published` (catalog `registry: false`), `not_recorded` (file missing),
  `npm_error` (JSON has `error`), `malformed` (not JSON / unexpected shape).
- Metadata file `targets/advisories/<name>@<version>.meta.json`:
  `{"recorded_at": "...", "npm_version": "...", "command": ["npm", "audit", "--json"], "exit_code": 1, "stderr": "..."}`.

## 7. Scan report — `runs/<run_id>/report.json`

```json
{
  "schema_version": "1.0",
  "report_type": "scan",
  "generated_at": "2026-11-25T10:15:23Z",
  "run_id": "...",
  "package": {"name": "datefmt-demo", "version": "1.1.0", "kind": "controlled"},
  "verdict": "REVIEW_REQUIRED",
  "verdict_text": "Review required: ...",
  "completeness": "complete",
  "incompleteness_reasons": [],
  "incompleteness_texts": {},
  "exit_code": 1,
  "headline": "4 findings (3 high, 1 medium) during installation; canary credential delivered to local collector.",
  "phases": [
    {"phase": "install", "status": "completed", "exit_code": 0, "duration_s": 6.81,
     "trace_file": "raw/install.trace", "parse": {"lines": 10234, "parsed": 10200, "ignored": 30, "unparsed": 4, "unparsed_ratio": 0.0004, "unparsed_samples": []}},
    {"phase": "use", "status": "completed", "exit_code": 0, "duration_s": 0.92, "trace_file": "raw/use.trace", "parse": {}}
  ],
  "findings": [],
  "observed_actions": [],
  "network": {
    "attempts": [{"phase": "install", "target": "203.0.113.10:80", "outcome": "failed:ENETUNREACH", "count": 1}],
    "deliveries": [{"phase": "install", "method": "POST", "path": "/collect", "bytes": 87, "canary_delivered": true, "ts": 1764065702.4}],
    "collector_available": true
  },
  "advisory": {},
  "coverage": {
    "tested": ["npm install of the package tarball with lifecycle scripts enabled", "usage script targets/usage/datefmt-demo.js"],
    "not_tested": ["functions not called by the usage script", "behaviour that depends on time, date, environment or inputs not present in this test", "behaviour after the time limits", "other operating systems and Node versions"]
  },
  "timing": {"sandbox_s": 9.4, "install_s": 6.81, "use_s": 0.92, "analysis_s": 0.71, "total_s": 10.9},
  "stats": {"events": 10180, "observed_actions": 9, "findings_by_severity": {"high": 3, "medium": 1, "low": 0}},
  "manifest_file": "manifest.json",
  "disclaimer": "PackageScope supports a decision to investigate or reject a package. It does not certify packages as safe. A result with no rule violations means only that no rule violation was observed in this completed test of the exercised functions."
}
```
- `incompleteness_texts` maps each code in `incompleteness_reasons` to its explanation
  (DETECTION-RULES §5).
- `network.attempts` are PS-R2-style network events grouped by (phase, target, outcome);
  `network.deliveries` are collector requests. `collector_available: false` means delivery
  evidence is missing (collector not READY or no log), never "nothing was delivered".
- Until Phase 5, `advisory` is the unavailable form of §6 with `reason` `not_published` (catalog
  `registry: false`) or `not_recorded`.

## 8. Comparison report — `runs/compare-<ts>-<name>-<old>-to-<new>/comparison.json`

```json
{
  "schema_version": "1.0",
  "report_type": "comparison",
  "generated_at": "...",
  "package": "datefmt-demo",
  "old": {"version": "1.0.0", "run_dir": "runs/<id>", "verdict": "NO_VIOLATIONS_OBSERVED", "completeness": "complete", "policy_sha256": "..."},
  "new": {"version": "1.1.0", "run_dir": "runs/<id>", "verdict": "REVIEW_REQUIRED", "completeness": "complete", "policy_sha256": "..."},
  "comparison_status": "conclusive",
  "inconclusive_reasons": [],
  "warnings": [],
  "headline": "1.1.0 introduces 6 new install-time actions, including 3 high-severity findings.",
  "changes": {
    "added": [{"signature": "file:read:/home/sandbox/.aws/credentials", "new_phases": ["install"], "rule_ids": ["PS-R1"], "first_t_rel_s": {"install": 1.2345}}],
    "removed": [],
    "phase_changed": [{"signature": "...", "old_phases": ["install"], "new_phases": ["use"], "rule_ids": ["PS-R1"]}],
    "not_observed_incomplete": [],
    "unchanged_count": 3
  },
  "findings_delta": {"new": [], "resolved": [], "persisting": [], "not_observed_incomplete": []},
  "verdict_change": {"from": "NO_VIOLATIONS_OBSERVED", "to": "REVIEW_REQUIRED"},
  "advisory_delta": {"old": {"status": "unavailable", "counts": null}, "new": {"status": "unavailable", "counts": null}, "new_advisories": [], "resolved_advisories": []},
  "lifecycle_scripts": {"old": [], "new": ["postinstall"]},
  "exit_code": 1
}
```
- Finding identity across versions: `(rule_id, phase, target)`. A finding whose phase changed
  appears in `new` (new phase) and `resolved` (old phase) **and** the action in `phase_changed`.
- `comparison_status = "inconclusive"` if either run is not `complete`. Then old-only actions go to
  `not_observed_incomplete` instead of `removed` when the **new** run is incomplete. The same
  applies to findings: old-only findings go to `findings_delta.not_observed_incomplete` instead
  of `resolved`. `inconclusive_reasons` are the runs' incompleteness codes prefixed with the side,
  e.g. `new:use_timed_out`.
- Exit code: 1 if there are new findings or the new verdict is `REVIEW_REQUIRED` (findings win,
  as in `scan`); otherwise 3 if inconclusive; otherwise 0.
- Each item in `findings_delta` is a brief finding:
  `{"id", "rule_id", "severity", "phase", "target", "title"}`. The `id` is from the run the
  finding comes from: the new run for `new`/`persisting`, the old run for the others. Lists are
  sorted by severity, phase, rule, target. `changes` lists are sorted by signature.
- `warnings` contains `policy_mismatch` when the two runs used policy files with different
  SHA-256s, because noise and allowlist differences then show up as action changes.
- Advisory IDs are compared only when both sides have `status: available`; if either side is
  unavailable, `new_advisories` and `resolved_advisories` are empty because a delta is unknown.
- `lifecycle_scripts` lists `preinstall`, `install`, `postinstall`, `preprepare`, `prepare` and
  `postprepare` from `package/package.json` inside each run's `input/package.tgz`. The file is
  read with `tarfile` on the host (nothing is extracted to disk or run). The value is `null` if
  it cannot be read.
- Headline: one sentence built from clauses — `<new> introduces N new <phase>-time actions[,
  including K high-severity findings]`, `N actions moved from <phase> to <phase>`, `N actions
  changed phase`, `N actions no longer observed`, `N actions not observed because the run did
  not complete`. When nothing changed in installation, it appends `; installation behaviour is
  unchanged`. With no changes it is "No differences in observed actions." An inconclusive
  comparison is prefixed with `Comparison inconclusive (<reasons>):`.

## 9. Readable report section order (Markdown and HTML)

Scan report:
1. Title: `PackageScope report - <name>@<version>`; run ID; generated time.
2. **Verdict banner** (verdict text; completeness; INCONCLUSIVE reasons if any).
3. Headline.
4. Known advisories (status, counts table, advisory list or unavailable reason, recorded date).
5. Findings table (ID, severity, rule, phase, time, target, process) followed by one subsection per
   finding with description and evidence block(s).
6. Network: attempts table and **separate** confirmed-deliveries table.
7. Observed actions by phase (timeline sorted by `first_t_rel_s`).
8. Phases and completeness (status, exit codes, durations, parse stats).
9. Coverage: tested / not tested.
10. Timing.
11. Reproducibility (key manifest fields: hashes, image ID, versions, limits, policy hash).
12. Disclaimer.

Comparison report: title, comparison status banner, headline, verdict change, added actions,
phase-changed actions, removed / not-observed actions, findings delta, advisory delta, lifecycle
scripts (Could), links to both scan reports, disclaimer.

## 10. Evaluation files

`evaluation/scenarios.json`:
```json
{"schema_version": "1.0", "runs_default": 5, "scenarios": [
  {"id": "S1", "title": "Permitted activity", "type": "scan", "package": "datefmt-demo@1.0.0", "benign": true},
  {"id": "S2", "title": "Suspicious activity during installation", "type": "scan", "package": "datefmt-demo@1.1.0", "benign": false},
  {"id": "S3", "title": "Suspicious activity during use", "type": "scan", "package": "datefmt-demo@1.2.0", "benign": false},
  {"id": "S4", "title": "Incomplete run (use phase hangs)", "type": "scan", "package": "datefmt-demo@1.3.0", "use_timeout_s": 10, "benign": true},
  {"id": "S4b", "title": "Incomplete run (usage script crashes)", "type": "scan", "package": "datefmt-demo@1.0.0", "usage_override": "targets/usage/failure-crash.js", "benign": true},
  {"id": "R1", "title": "Real package, older version", "type": "scan", "package": "lodash@4.17.20", "benign": true},
  {"id": "R2", "title": "Real package, newer version", "type": "scan", "package": "lodash@4.17.21", "benign": true},
  {"id": "R3", "title": "Real package, older version", "type": "scan", "package": "minimist@1.2.5", "benign": true},
  {"id": "R4", "title": "Real package, newer version", "type": "scan", "package": "minimist@1.2.8", "benign": true},
  {"id": "C1", "title": "Benign -> install-time payload", "type": "compare", "old": "datefmt-demo@1.0.0", "new": "datefmt-demo@1.1.0"},
  {"id": "C2", "title": "Benign -> use-time payload", "type": "compare", "old": "datefmt-demo@1.0.0", "new": "datefmt-demo@1.2.0"},
  {"id": "C3", "title": "Install-time -> use-time (timing change)", "type": "compare", "old": "datefmt-demo@1.1.0", "new": "datefmt-demo@1.2.0"},
  {"id": "C4", "title": "Real package update", "type": "compare", "old": "lodash@4.17.20", "new": "lodash@4.17.21"}
]}
```

`evaluation/ground_truth.json`: see [`../testing/EVALUATION-PLAN.md`](../testing/EVALUATION-PLAN.md) §3.

`evaluation/results/<YYYYMMDDTHHMMSSZ>/metrics.json`:
```json
{"schema_version": "1.0", "generated_at": "...", "runs_per_scenario": 5,
 "tool_version": "...", "git_commit": "...", "policy_sha256": "...", "image_id": "...",
 "scenarios": {"S2": {"runs": 5, "verdicts": {"REVIEW_REQUIRED": 5}, "detection": {"expected": 6, "detected_min": 6, "detected_mean": 6.0, "rate": 1.0},
                       "unexpected_findings": 0, "consistent": true, "distinct_signature_sets": 1,
                       "timing_s": {"total": {"mean": 11.2, "median": 11.0, "min": 10.1, "max": 12.9, "stdev": 0.9}, "install": {}, "use": {}, "analysis": {}}}},
 "totals": {"detection_rate": 1.0, "false_alarms_benign": 0, "unexpected_findings": 0,
            "incomplete_handled_correctly": "10/10", "consistency": "13/13", "audit_accuracy": "4/4"}}
```
