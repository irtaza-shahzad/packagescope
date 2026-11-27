# Architecture — PackageScope

> Status: **as built (v1.0.0)**. This describes the implementation on the Phase 8 release
> branch; the linked specifications give the detailed contracts.

Detailed contracts: [`SANDBOX-SPEC.md`](SANDBOX-SPEC.md), [`DETECTION-RULES.md`](DETECTION-RULES.md),
[`DATA-CONTRACTS.md`](DATA-CONTRACTS.md), [`CLI-SPEC.md`](CLI-SPEC.md),
[`TARGET-PACKAGES.md`](TARGET-PACKAGES.md), [`REPOSITORY-LAYOUT.md`](REPOSITORY-LAYOUT.md).
Decisions: [`../decisions/`](../decisions/).

---

## 1. System context

```mermaid
flowchart TB
  Reviewer([Developer / reviewer]) -->|CLI commands| PS[PackageScope<br/>Python CLI on Windows host]
  PS -->|prep only, internet| NPM[(npm registry<br/>npm pack / npm audit)]
  PS -->|docker CLI| DD[Docker Desktop + WSL2]
  DD --> NET{{packagescope-net<br/>internal bridge, no internet}}
  NET --- SBX[Sandbox container<br/>per run]
  NET --- COL[Collector container<br/>per run]
  PS -->|writes| OUT[(runs/ reports<br/>JSON, MD, HTML)]
  PS -->|reads frozen scenarios| EVAL[(evaluation/ scenarios<br/>ground truth and results)]
  PS -->|reads offline| AUD[(targets/advisories/<br/>recorded npm audit JSON)]
  Reviewer -->|reads| OUT
```

There are two kinds of activity with a hard separation:

| Activity | Where | Network | Executes package code? |
|---|---|---|---|
| **Preparation** (`prep`, `env build`) | Host + Docker build | Internet allowed | **No.** Only `npm pack --ignore-scripts`, `npm install --package-lock-only --ignore-scripts`, `npm audit --json`, `docker build` |
| **Analysis** (`scan`, `compare`, `evaluate`, `report`) | Host orchestrates; packages run only inside the sandbox container | Sandbox has no internet; only the collector | Yes, but only inside the sandbox |

## 2. Components

| Component | Module | Responsibility |
|---|---|---|
| CLI | `packagescope.cli`, `packagescope.report.console` | Argument parsing, command dispatch, ASCII console summaries, exit codes |
| Config & paths | `packagescope.config` | Repository root discovery, default paths, timeouts, image/network names |
| Catalog | `packagescope.catalog` | Load `targets/catalog.json` (+ `catalog.lock.json`), validate package specs, resolve tarball/usage/advisory paths, verify SHA-256 |
| Test-package builder | `packagescope.prep.build_targets` | Deterministic `.tgz` builds of controlled packages |
| Vendor & advisory prep | `packagescope.prep.vendor`, `packagescope.prep.advisories` | `npm pack` real packages; record `npm audit --json` (host, internet) |
| Docker wrapper | `packagescope.sandbox.docker` | Thin, typed wrapper over `docker` CLI (build, network, run, inspect, logs, stop, kill, rm) with timeouts |
| Sandbox runner | `packagescope.sandbox.runner` | Create run dir, copy inputs, start collector, run sandbox, watchdog, collect raw outputs, write manifest, clean up |
| Trace parser | `packagescope.trace.parser` | Parse strace lines into syscall records (handles unfinished/resumed, signals, exits) |
| Process tree | `packagescope.trace.process_tree` | pid → parent, exe, argv; attribution of syscalls to processes |
| Event builder & normalizer | `packagescope.trace.events`, `packagescope.trace.normalize` | Classify syscalls into file/process/network events; normalize targets; build signatures; evidence |
| Policy | `packagescope.analysis.policy` | Load and hash TOML policy (sensitive patterns, allowlists, noise prefixes, endpoint labels) |
| Rules engine | `packagescope.analysis.rules` | Evaluate PS-R1..R5 into deduplicated findings |
| Assessment | `packagescope.analysis.assess`, `packagescope.analysis.observed` | Combine events, delivery, rules and observed actions before reporting |
| Completeness & verdict | `packagescope.analysis.verdict` | Phase statuses → completeness → verdict → exit code |
| Collector analysis | `packagescope.analysis.delivery` | Parse collector JSONL; detect canary in bodies |
| Comparison | `packagescope.analysis.compare` | Diff two scan results |
| Advisory summarizer | `packagescope.advisory.summary` | Summarize recorded `npm audit` JSON or explain unavailability |
| Report builders | `packagescope.report.{builder,files,markdown,html}` | Build `report.json`/`comparison.json`; render MD and HTML (Jinja2, autoescape) |
| Evaluation | `packagescope.evaluation.{runner,metrics,outputs}` | Run scenarios sequentially N times; compute frozen-ground-truth metrics; write JSON, Markdown and CSV outputs |
| Sandbox image | `sandbox/image/` | Dockerfile, `harness.sh` (runs phases under strace), `collector.js` |

The CLI composes preparation, sandbox, analysis, advisory, reporting and evaluation. The scan
runner calls the trace/event and assessment layers, then writes a report. The evaluator reuses
the same scan runner and compares saved scan evidence; it never runs two scans concurrently.
Shared dataclasses live in `packagescope.models`.

## 3. Scan data flow

```mermaid
flowchart LR
  A[package spec<br/>name@version] --> B[Catalog lookup<br/>+ SHA-256 verify]
  B --> C[Run dir<br/>runs/&lt;run_id&gt;/input]
  C --> D[Collector up]
  D --> E[Sandbox run<br/>install phase → use phase<br/>under strace]
  E --> F[raw/: traces, exits,<br/>phases.log, logs, collector.jsonl]
  F --> G[Parser + process tree]
  G --> H[events.jsonl]
  H --> I[Rules engine<br/>policy TOML]
  F --> J[Delivery analysis<br/>canary match]
  J --> I
  I --> K[Findings]
  F --> L[Phase status →<br/>completeness → verdict]
  B --> M[Advisory summary<br/>recorded npm audit]
  K --> N[report.json]
  L --> N
  M --> N
  N --> O[report.md / report.html]
  N --> P[Comparison or evaluation<br/>can reuse saved report evidence]
```

## 4. Scan sequence

```mermaid
sequenceDiagram
  participant U as Reviewer
  participant CLI as packagescope (host)
  participant D as Docker
  participant C as Collector
  participant S as Sandbox
  U->>CLI: scan datefmt-demo@1.1.0
  CLI->>CLI: validate spec, verify tarball hash, create runs/<id>/
  CLI->>D: docker run -d collector (alias "collector", /out = raw/collector)
  D->>C: start, print READY
  CLI->>D: docker run --rm sandbox (limits, internal net, input:ro, raw:rw)
  D->>S: harness.sh
  S->>S: read canary from stdin, plant canaries
  S->>S: install phase: strace npm install --offline /input/package.tgz
  S-->>C: (malicious versions) HTTP POST
  S->>S: use phase: strace node usage.js
  S-->>CLI: container exits (or watchdog kills it)
  CLI->>D: docker stop collector
  CLI->>CLI: parse traces, build events, evaluate rules, verdict
  CLI->>CLI: summarize advisory, write report.json/md/html
  CLI-->>U: console summary + exit code (0/1/3/4)
```

## 5. Compare flow

`compare A B` = `scan A` followed by `scan B` (or reuse `--old-run/--new-run`) →
`analysis.compare` diffs observed-action signatures with phase sets and findings →
`comparison.json/md/html` in `runs/compare-<timestamp>-<name>-<old>-to-<new>/`.
`evaluate` runs frozen scan scenarios sequentially, reuses each repeat's reports for comparison
scenarios, and writes `metrics.json`, `summary.md`, `runs.csv` and archived reports under the
selected output directory. See DATA-CONTRACTS §8 and the
[evaluation plan](../testing/EVALUATION-PLAN.md).

## 6. Run directory (one per scan)

```
runs/<run_id>/
  input/                    # copies mounted read-only into the sandbox
    package.tgz
    usage.js
  raw/                      # mounted read-write as /out
    install.trace  use.trace
    install.exit   use.exit
    install.stdout.log install.stderr.log use.stdout.log use.stderr.log
    phases.log              # "<event> <epoch>" lines written by harness
    harness.log
    collector/collector.jsonl
  manifest.json
  events.jsonl
  parse_stats.json
  report.json  report.md  report.html
```

`run_id` format: `YYYYMMDDTHHMMSSZ-<name>-<version>-<4 hex>` (UTC). `runs/` is git-ignored.

## 7. Trust boundaries

```mermaid
flowchart LR
  subgraph T1["Trusted: host"]
    H[PackageScope code, repo, user files]
  end
  subgraph T2["Untrusted: sandbox container"]
    P[Target package code<br/>npm lifecycle scripts<br/>usage script]
  end
  subgraph T3["Semi-trusted: collector"]
    CO[Collector - our code,<br/>receives untrusted data]
  end
  H -- "read-only copies only" --> P
  P -- "raw files in runs/<id>/raw (untrusted data!)" --> H
  P -- "HTTP over internal net" --> CO
  CO -- "collector.jsonl (untrusted data!)" --> H
```

Everything that crosses back to the host (trace contents, stdout, collector bodies) is **untrusted
data**: parsers must be robust to garbage, and renderers must escape it (FR-RPT-11). Size limits
(`ulimit -f`, `-s 256`, collector body cap) bound resource use. See
[`../security/THREAT-MODEL.md`](../security/THREAT-MODEL.md).

## 8. Error handling strategy

| Failure | Handling | Result |
|---|---|---|
| Docker CLI missing / daemon down | Detect before run; message with remediation | Exit 4, no report |
| Image or network missing | Message: run `packagescope env build` / `env up` (scan auto-creates network) | Exit 4 |
| Tarball hash mismatch | Refuse to run | Exit 4 |
| Install phase non-zero / timeout | Use phase `not_run`; report produced | `INCONCLUSIVE` or `REVIEW_REQUIRED`, exit 3/1 |
| Use phase non-zero / timeout | Report produced | `INCONCLUSIVE` or `REVIEW_REQUIRED` |
| Trace missing / empty / unparsed ratio ≥ 1% | Phase status `error` | Incomplete |
| Collector log missing | Incompleteness reason `collector_log_missing` | Incomplete |
| Host watchdog fires | `docker kill`, status `timed_out` for running phase | Incomplete |
| Unexpected exception in analysis | Report not produced; raw files kept for investigation | Exit 4 |

Containers are always cleaned in a `finally` block (FR-SBX-11).

## 9. Design-to-implementation notes

- The default sandbox hardening worked with `strace` on Docker Desktop, so the ADR-0001
  `SYS_PTRACE` and `seccomp=unconfined` fallbacks were not used. The actual flags are in
  `sandbox.runner.hardening_args()`.
- The host writes only tarball and usage-script copies into the per-run input directory. The
  container receives that directory read-only and a separate per-run output mount. The package
  can still tamper with its own output files because it shares their container user; see
  [Threat Model T5](../security/THREAT-MODEL.md).
- Preparation records npm advisory snapshots. Scans read those files offline and display an
  explicit unavailable state for packages without a recorded snapshot.
- The final five-repeat evaluation and representative raw traces are retained under
  [`evaluation/results/final/`](../../evaluation/results/final/), while ordinary `runs/` are
  ignored by Git.

## 10. Key design decisions (summary)

| ADR | Decision |
|---|---|
| [ADR-0001](../decisions/ADR-0001-strace-in-docker.md) | Behaviour monitoring with `strace -f` inside a Linux container |
| [ADR-0002](../decisions/ADR-0002-host-python-orchestrator.md) | Host-side Python orchestrator, standard library first, Docker via CLI |
| [ADR-0003](../decisions/ADR-0003-offline-sandbox-and-collector.md) | Internal Docker network + per-run local collector + canary secrets |
| [ADR-0004](../decisions/ADR-0004-verdict-vocabulary.md) | Verdict vocabulary that never says "safe"; incomplete is never clean |
| [ADR-0005](../decisions/ADR-0005-recorded-advisories.md) | `npm audit` recorded during preparation, read offline |
| [ADR-0006](../decisions/ADR-0006-controlled-test-packages.md) | Deterministic, guarded controlled test packages |
| [ADR-0007](../decisions/ADR-0007-signature-based-comparison.md) | Version comparison by normalized action signatures at phase granularity |
