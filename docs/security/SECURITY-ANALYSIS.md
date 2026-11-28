# Security Analysis — PackageScope

> **Course deliverable** ("security analysis: discussion on your findings/results/performance/
> lessons"). Phase 7 measurements below come from the committed
> [metrics](../../evaluation/results/final/metrics.json) and
> [summary](../../evaluation/results/final/summary.md). Phase 8 completes the discussion.

| Field | Value |
|---|---|
| Tool version during evaluation | `0.1.0.dev0` ([metrics](../../evaluation/results/final/metrics.json)) |
| Evaluation run | 26 Nov 2026, five repeats, source commit `c7a857ae53862d28fdca82b410808f40fbaffbff`; [results](../../evaluation/results/final/) |
| Environment | Windows 10, Docker Desktop 29.5.3, sandbox image `sha256:c632fec4f70180b236489a0bdfeb1f9d4f85ee87ca109f948808b01ed1637e2f`; see [manifest](../../evaluation/results/final/scenarios/S2/repeat-1/manifest.json) |

## 1. Summary

PackageScope combines recorded npm advisories with behaviour observed during install and use in
an offline Docker sandbox. In the frozen five-repeat evaluation, it detected all expected findings
in both controlled malicious scenarios in every run; the overall detection rate was 1.0.
The benign scenarios produced 0 false alarms and the malicious scenarios produced 0 unexpected
findings. All 13 scenarios had consistent verdicts and finding/action signatures. All 10 deliberately
incomplete runs were reported as inconclusive. S3 produced 0 install-phase findings but 7 use-phase
findings per run, showing why installation alone is insufficient for this case. These observations
apply to the selected packages and exercised functions, not to untested package behaviour.
All measurements are in the committed [metrics](../../evaluation/results/final/metrics.json).

## 2. Problem and security goals

An npm package can contain a known vulnerability without visibly suspicious behaviour in a
short test, or it can perform an unexpected action without a known advisory. A package update
can preserve its public API while adding a lifecycle script or delayed use-time action. This is
especially relevant when a developer accepts a suggested dependency without inspecting its
contents. PackageScope supports an investigation decision by showing both recorded known
warnings and observed behaviour, while keeping the two kinds of evidence distinct.

The [product goals](../product/PRD.md) are to summarize recorded advisories (G1), observe
install and use actions with raw evidence (G2), compare versions and phase changes (G3), explain
findings and incomplete runs (G4), and evaluate the controlled scenarios (G5). A verdict of
`NO_VIOLATIONS_OBSERVED` is available only for a complete run with no rule findings. A failed,
timed-out or unparseable run is `INCONCLUSIVE`, or `REVIEW_REQUIRED` if findings were observed;
neither outcome certifies the package.

## 3. Approach

The [architecture](../architecture/ARCHITECTURE.md) combines recorded `npm audit` snapshots with
`strace` observations from an isolated, offline Docker install and usage run. A per-run fake canary
credential and a local collector distinguish attempted network connections from confirmed delivery.
Five detection rules turn observed events into findings; run completeness controls the verdict.
Version comparison matches normalized action signatures and finding identities across saved scans.

## 4. Experimental setup

The frozen [scenario matrix](../../evaluation/scenarios.json) has S1–S4b, four real-package scans
(R1–R4), and four comparisons (C1–C4). The [ground truth](../../evaluation/ground_truth.json) was
written from controlled package source and the pre-existing [evaluation plan](../testing/EVALUATION-PLAN.md)
before this evaluation. Each scenario ran five times; comparisons reused that repeat's scan evidence.
The source commit was `c7a857ae53862d28fdca82b410808f40fbaffbff`, the policy SHA-256 was
`0e9b2bb7b3d4ad430ee971c6f188512a9265ec5ee1be22f59be88ee3e8050c16`, and the sandbox
image ID is recorded above. `packagescope doctor` passed all checks before the run. Scans ran
one at a time on the Windows 10 / Docker Desktop host. The frozen input SHA-256 values and the
complete environment details are in [metrics.json](../../evaluation/results/final/metrics.json)
and the [S2 manifest](../../evaluation/results/final/scenarios/S2/repeat-1/manifest.json).

## 5. Results

### 5.1 Detection of introduced actions (S2, S3)

Both S2 (install) and S3 (use) detected 7/7 expected findings in each of five runs: minimum 7,
mean 7, rate 1.0 in each scenario. PS-R5 was implemented, so its optional expectation was counted.
Overall detection rate: 1.0. The table is copied from the [measured finding rows](../../evaluation/results/final/metrics.json).

| Finding | S2 install | S3 use |
|---|---:|---:|
| PS-R1 `/home/sandbox/.aws/credentials` | 5/5 | 5/5 |
| PS-R3 `/usr/bin/uname` | 5/5 | 5/5 |
| PS-R2 `203.0.113.10:80` | 5/5 | 5/5 |
| PS-R2 `dns-resolver:53` | 5/5 | 5/5 |
| PS-R2 `collector:8080` | 5/5 | 5/5 |
| PS-R4 `collector:8080` (canary delivered) | 5/5 | 5/5 |
| PS-R5 `/home/sandbox/.aws/credentials` | 5/5 | 5/5 |

### 5.2 Why install-only review is insufficient (S3 / C2)

S3 had 0 install-phase findings across all five runs and 7 use-phase findings in each run.
Its [first report](../../evaluation/results/final/scenarios/S3/repeat-1/report.json) records the
sensitive-file read, process execution, network attempts and collector delivery under `use`.
C2 compares S1 to S3: all five expected action signatures were added in the use phase, and the
verdict changed from `NO_VIOLATIONS_OBSERVED` to `REVIEW_REQUIRED`.
The [C2 evidence](../../evaluation/results/final/scenarios/C2/repeat-1/comparison.json) includes
`file:read:/home/sandbox/.aws/credentials` and `network:connect:collector:8080` in the added
actions. The underlying [S3 report](../../evaluation/results/final/scenarios/S3/repeat-1/report.json)
points to `raw/use.trace` lines 28 (credential read) and 55 (collector connection); the
[retained trace](../../evaluation/results/final/scenarios/S3/repeat-1/raw/use.trace) permits direct
inspection. C2 met the frozen comparison assertions in 5/5 repeats
([metrics](../../evaluation/results/final/metrics.json)).

### 5.3 False alarms (S1, R1–R4)

S1 and R1–R4 produced 0 behavioural findings in every run; S4 and S4b also produced 0 findings,
although their runs were incomplete. Total benign-scenario false alarms: 0. The malicious
scenarios produced 0 findings outside their frozen finding identities. These figures are from
[metrics.json](../../evaluation/results/final/metrics.json); absence of observed rule violations
does not establish anything about unexercised behaviour.

### 5.4 Incomplete runs (S4, S4b)

S4 timed out in the use phase (`use_timed_out`) and S4b's usage script failed (`use_failed`).
Each was `INCONCLUSIVE` and `incomplete` in all five repeats. Correct incomplete handling was
10/10; no incomplete run received `NO_VIOLATIONS_OBSERVED`. See the
[metrics](../../evaluation/results/final/metrics.json) and the first [S4](../../evaluation/results/final/scenarios/S4/repeat-1/report.json)
and [S4b](../../evaluation/results/final/scenarios/S4b/repeat-1/report.json) reports.

### 5.5 Consistency across repeated runs

All 13 scenarios had the same verdict/status and the same set of finding identities and observed
action signatures across their five repeats: consistency 13/13, with one distinct signature set
per scenario. This set-based measure ignores timing and event IDs, which vary between runs.
See [metrics.json](../../evaluation/results/final/metrics.json).

### 5.6 Network attempts vs confirmed delivery

The [network rows](../../evaluation/results/final/metrics.json) aggregate five attempts for each
endpoint in each malicious scenario. `in_progress` is a `connect` observation, not proof of
delivery; the local collector separately confirmed a request containing the fake canary.

| Scenario/phase | Endpoint | Attempts | Connection outcome | Delivery confirmed | Canary delivered |
|---|---|---:|---|---|---|
| S2/install | `203.0.113.10:80` | 5 | `failed:ENETUNREACH` | No | No |
| S2/install | `collector:8080` | 5 | `in_progress` | Yes | Yes |
| S2/install | `dns-resolver:53` | 5 | `connected` | No | No |
| S3/use | `203.0.113.10:80` | 5 | `failed:ENETUNREACH` | No | No |
| S3/use | `collector:8080` | 5 | `in_progress` | Yes | Yes |
| S3/use | `dns-resolver:53` | 5 | `connected` | No | No |

### 5.7 Advisory summary accuracy

All four recorded summaries matched the corresponding committed raw `npm audit` JSON, including
the `metadata.vulnerabilities` counts and deduplicated advisory source IDs: 4/4. The snapshots
were recorded on 25 Nov 2026 UTC; the timestamps and counts below are in the
[R-scenario reports](../../evaluation/results/final/scenarios/R1/repeat-1/report.json) and
[metrics](../../evaluation/results/final/metrics.json). Raw files are in
[`targets/advisories/`](../../targets/advisories/).

| Scenario/package | Recorded UTC | High | Critical | Total | Matches raw |
|---|---|---:|---:|---:|---|
| R1 `lodash@4.17.20` | 19:28:35 | 1 | 0 | 1 | Yes |
| R2 `lodash@4.17.21` | 19:28:43 | 1 | 0 | 1 | Yes |
| R3 `minimist@1.2.5` | 19:28:51 | 0 | 1 | 1 | Yes |
| R4 `minimist@1.2.8` | 19:28:59 | 0 | 0 | 0 | Yes |

These are recorded audit results, not a claim about the current npm registry state.

### 5.8 Version comparison (C1–C4)

All four comparisons met their frozen assertions in every repeat: 20/20. C1 added the five
expected install-phase action signatures; C2 added the same signatures in the use phase; C3
showed their phase change from install to use; C4 added or removed no action signatures and
introduced no new findings. C1 and C2 also showed the expected verdict change from
`NO_VIOLATIONS_OBSERVED` to `REVIEW_REQUIRED`. The per-scenario counts and report links are in
[metrics.json](../../evaluation/results/final/metrics.json).

### 5.9 Performance

The mean total time for every scan scenario except S4 was below the evaluation goal of 60 seconds.
S4's mean total was 17.957 seconds and includes its deliberate timeout. The complete per-scenario
sandbox, install, use, analysis and total mean/median/min/max/sample-stdev table is copied below
from the committed [summary](../../evaluation/results/final/summary.md) and
[metrics](../../evaluation/results/final/metrics.json). These are wall-clock observations on one
Docker Desktop host; they do not isolate `strace` overhead from container startup or host load.

| Scenario | Phase | Mean | Median | Min | Max | Stdev |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | sandbox | 11.409 | 11.497 | 11.028 | 11.607 | 0.228 |
| R1 | install | 9.736 | 9.811 | 9.434 | 9.897 | 0.186 |
| R1 | use | 0.163 | 0.16 | 0.147 | 0.186 | 0.016 |
| R1 | analysis | 0.75 | 0.72 | 0.678 | 0.886 | 0.08 |
| R1 | total | 15.056 | 15.082 | 14.464 | 15.629 | 0.423 |
| R2 | sandbox | 12.052 | 12.325 | 11.274 | 12.583 | 0.572 |
| R2 | install | 10.033 | 9.975 | 9.499 | 10.907 | 0.528 |
| R2 | use | 0.37 | 0.17 | 0.133 | 0.695 | 0.295 |
| R2 | analysis | 0.765 | 0.69 | 0.566 | 0.966 | 0.181 |
| R2 | total | 15.715 | 15.844 | 14.92 | 16.382 | 0.683 |
| R3 | sandbox | 4.482 | 4.494 | 4.195 | 4.889 | 0.261 |
| R3 | install | 2.653 | 2.619 | 2.538 | 2.77 | 0.107 |
| R3 | use | 0.167 | 0.14 | 0.124 | 0.241 | 0.05 |
| R3 | analysis | 0.311 | 0.306 | 0.25 | 0.387 | 0.057 |
| R3 | total | 7.686 | 7.479 | 7.035 | 9.164 | 0.858 |
| R4 | sandbox | 5.121 | 4.891 | 4.23 | 6.406 | 0.862 |
| R4 | install | 3.18 | 3.143 | 2.679 | 3.746 | 0.505 |
| R4 | use | 0.156 | 0.149 | 0.124 | 0.184 | 0.027 |
| R4 | analysis | 0.382 | 0.34 | 0.307 | 0.479 | 0.081 |
| R4 | total | 8.405 | 8.184 | 7.436 | 9.911 | 1.002 |
| S1 | sandbox | 4.934 | 4.619 | 4.169 | 6.312 | 0.908 |
| S1 | install | 2.964 | 2.784 | 2.636 | 3.81 | 0.486 |
| S1 | use | 0.175 | 0.159 | 0.107 | 0.29 | 0.071 |
| S1 | analysis | 0.351 | 0.379 | 0.283 | 0.422 | 0.062 |
| S1 | total | 8.682 | 8.322 | 6.929 | 12.08 | 2.069 |
| S2 | sandbox | 5.392 | 5.472 | 4.315 | 6.111 | 0.691 |
| S2 | install | 3.491 | 3.571 | 2.899 | 3.867 | 0.361 |
| S2 | use | 0.266 | 0.179 | 0.102 | 0.708 | 0.249 |
| S2 | analysis | 0.365 | 0.339 | 0.264 | 0.538 | 0.112 |
| S2 | total | 9.058 | 8.399 | 7.368 | 11.585 | 1.647 |
| S3 | sandbox | 5.427 | 5.198 | 4.408 | 7.217 | 1.063 |
| S3 | install | 3.333 | 3.255 | 2.682 | 4.239 | 0.571 |
| S3 | use | 0.268 | 0.257 | 0.175 | 0.389 | 0.087 |
| S3 | analysis | 0.407 | 0.374 | 0.27 | 0.711 | 0.178 |
| S3 | total | 8.897 | 8.477 | 7.73 | 11.736 | 1.65 |
| S4 | sandbox | 14.57 | 14.426 | 14.391 | 15.19 | 0.347 |
| S4 | install | 2.659 | 2.623 | 2.602 | 2.772 | 0.069 |
| S4 | use | 10.069 | 10.068 | 10.052 | 10.086 | 0.012 |
| S4 | analysis | 0.328 | 0.316 | 0.247 | 0.407 | 0.067 |
| S4 | total | 17.957 | 17.889 | 17.423 | 18.457 | 0.423 |
| S4b | sandbox | 4.299 | 4.168 | 4.078 | 4.886 | 0.333 |
| S4b | install | 2.602 | 2.599 | 2.382 | 2.838 | 0.178 |
| S4b | use | 0.267 | 0.212 | 0.09 | 0.677 | 0.235 |
| S4b | analysis | 0.266 | 0.265 | 0.243 | 0.29 | 0.022 |
| S4b | total | 7.338 | 7.357 | 6.9 | 7.665 | 0.287 |

## 6. Security of PackageScope itself

The tool handles untrusted package code only in a disposable Linux container. Host-side
preparation fetches tarballs and records advisories with npm scripts disabled; package
installation and the usage script run only in Docker. Each scan verifies the tarball against the
catalog lock, mounts only per-run input copies read-only and a separate output directory, passes
the random fake canary over stdin, and attaches the sandbox to an internal Docker network. The
container runs without root privileges, Linux capabilities or privilege escalation, and with
memory, CPU, process, file-size and time limits. The local collector is a separate container
on that network. These controls and their remaining risks are recorded in the
[safety policy](SAFETY-POLICY.md) and [threat model](THREAT-MODEL.md) (T1–T4, T9–T10).

The [strace verification](../decisions/ADR-0001-strace-in-docker.md) found that the default
Docker seccomp profile worked with `--cap-drop ALL` and `no-new-privileges`; the optional
`SYS_PTRACE` and `seccomp=unconfined` fallbacks were not used. That verification is specific to
this Docker Desktop setup. Container isolation reduces exposure but cannot rule out a Docker or
kernel escape. The collector receives package-controlled HTTP data, and trace files, logs and
stdout return to the host as untrusted data. The parser tolerates unrecognized lines, while HTML
rendering escapes package-originated text; these measures address the risks in T6–T7 but do not
turn a report into a guarantee of integrity.

The most important residual integrity risk is [T5](THREAT-MODEL.md): `strace` and the package
run under the same container user. A deliberately evasive package could modify its trace in the
container's temporary directory or its phase-output files in the writable output area, or detect
tracing and change behaviour (T11).
Missing, empty and heavily unparseable traces cause an incomplete verdict, but plausible forged
trace data might escape those checks. The local collector's canary-delivery observation is
independent of the trace, yet it covers only traffic sent to that collector. Separating tracer
privileges or streaming traces outside the package container is future work.

## 7. Limitations

**Coverage is bounded by the test.** The usage script exercises selected functions with selected
inputs for a limited time. A payload triggered only by a different argument, date, operating
system, CI environment or later invocation can be missed. Code can also detect Docker or
`ptrace` and suppress its actions. The observed verdict therefore describes this run, never the
package as a whole. A known vulnerability may have no suspicious runtime action, and a runtime
finding need not correspond to an advisory.

**The catalog and monitor are deliberately narrow.** The offline sandbox accepts the selected
dependency-free packages; it does not resolve arbitrary transitive dependencies through a
registry mirror. The tracer captures selected syscalls and bounded strings. Rules interpret file
access, process execution and network connections, but do not inspect the full contents of
written files or decode DNS queries into names. An unmonitored syscall or a misleading trace can
affect the result. Recorded npm advisories are snapshots from the preparation date, not live
registry queries during a scan.

**The evaluation is small and partly constructed.** The controlled malicious packages were
written with the rule set in mind, so their perfect detection in the frozen scenarios is evidence
that the implementation handles those cases, not an unbiased estimate of detection on unknown
malware. The four selected real-package scans and all repeated runs were measured on one Windows
10 / Docker Desktop host. The zero false alarms and consistency results in §5 do not imply the
same rates for other packages, systems or workloads. A complete run with no rule violations
observed remains a narrow observation, not a certification.

## 8. Lessons learned

The [ADR-0001 measurement](../decisions/ADR-0001-strace-in-docker.md) showed that where traces
are written matters on Docker Desktop: writing to a bind mount was substantially slower than
writing inside the container and copying the result. `--seccomp-bpf` reduced tracer overhead
while preserving the key credential-read and network detections in that verification. Both
choices retained the sandbox isolation flags. Parsing the noisy install trace also required
process attribution and normalization before version comparisons became useful; a raw line-by-line
diff would mix package actions with npm and container noise.

An explicit completeness state was as important as a detection rule. The ten deliberately
incomplete runs in §5.4 demonstrate that a timeout or failed usage script must remain visible
even when no finding is observed. Network `connect` events likewise establish an attempt, not
delivery; the local collector supplied separate evidence when the fake canary actually arrived.
The report pipeline must treat traces, package names and collector bodies as untrusted input even
though the orchestration code itself is trusted.

Freezing the scenario matrix and ground truth before collecting results made the evaluation
auditable. Task-sized commits, Docker gates and archived manifests kept implementation changes
separate from measured evidence. The limited schedule favored a small offline catalog and
honest coverage statements over claims about packages the tool never exercised.

## 9. Future work

An offline registry mirror and dependency-tree model would allow transitive dependencies to be
examined under the same isolation policy. Multiple usage scripts, varied inputs and delayed
execution could expose conditional payloads. Static package diffs could guide which functions
to exercise, while DNS query decoding could make network evidence easier to interpret.

For stronger trace integrity, run the tracer under a separate privilege boundary or stream its
output to a protected collector that package code cannot edit. An eBPF monitor is another
possible approach, but it would need a new privilege and portability review. CI integration
could repeat the scan on updates with pinned images, inputs and policies. None of these changes
remove the need to label incomplete tests and state the exercised coverage.

## References

1. Socket Research Team. *Jscrambler npm Package Compromised in Supply Chain Attack.* <https://socket.dev/blog/jscrambler-supply-chain-attack>
2. npm Documentation. *npm audit.* <https://docs.npmjs.com/cli/npm-audit/>
3. strace(1) manual. <https://man7.org/linux/man-pages/man1/strace.1.html>
4. Docker documentation — networking (`--internal`), security (capabilities, seccomp). <https://docs.docker.com/>
