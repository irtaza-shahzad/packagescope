# Scope Decisions

This document records exactly what is built, what is simplified relative to the proposal, and what
is deliberately left out, so that agents do not over-build and the owner can justify choices to the
evaluator. Changes to this file require a note in `docs/plan/WORKLOG.md`.

## 1. Verdict on the proposal's feasibility

The approved proposal is already modest and **nothing in it has to be removed** to fit 4 days. The
proposal itself excludes the expensive items (dashboard, discovery, live malware, other
ecosystems). The real risk is not feature count but **depth**: strace parsing edge cases, sandbox
permissions on Docker Desktop, and npm noise. So the plan keeps every proposal objective but
**simplifies how deep each one goes** (section 3) and keeps a prioritized **cut list** for
emergencies (section 5).

## 2. In scope (core)

| Area | Included |
|---|---|
| Ecosystem / OS | npm packages, executed only in a Linux container (Debian bookworm, Node 22) |
| Packages | 3 packages: `datefmt-demo` (controlled, 4 versions), `lodash` (real, 2 versions), `minimist` (real, 2 versions) — within the proposal's "three to five" |
| Scenarios | The 4 proposal scenarios S1–S4 + comparisons C1–C4 |
| Monitoring | `strace -f` on selected syscalls: process creation/exec, file open/create, network connect/send |
| Phases | Install phase (`npm install` of the tarball, incl. lifecycle scripts) and use phase (usage script) |
| Rules | PS-R1 sensitive file access, PS-R2 network attempt, PS-R3 unexpected program, PS-R4 confirmed delivery (collector). PS-R5 exfiltration chain is *Should* |
| Advisories | Summary of `npm audit --json` recorded during preparation; explicit `UNAVAILABLE` state |
| Comparison | ADDED / REMOVED / PHASE_CHANGED actions + finding and advisory deltas |
| Reports | JSON (machine-readable), Markdown (readable), HTML (self-contained, *Should*) |
| Interface | Command-line interface only |
| Evaluation | Detection, false alarms, analysis time, consistency (5 repeats), audit accuracy, attempt-vs-delivery |
| Safety | Offline internal network, fake per-run canaries, non-root, dropped capabilities, CPU/memory/PID/time limits, no host mounts except per-run copies |

## 3. Simplifications (what the proposal says → how deep we go)

| Proposal statement | Simplification for the 4-day build | Why |
|---|---|---|
| "Record relevant file access, launched programs and network attempts" | Trace a fixed syscall list only (`execve`, `execveat`, `open*`, `creat`, `connect`, `sendto`, `sendmsg`, `clone*`, `fork`, `vfork`). No `read`/`write` payload capture, no `stat`-family probes | Keeps traces small and parsing tractable |
| "Network attempts" | Only `AF_INET`/`AF_INET6` count as network. `AF_UNIX` (e.g. nscd) and `AF_NETLINK` (glibc interface checks) are ignored. DNS lookups appear as attempts to `dns-resolver:53`; the queried hostname is **not** decoded | Decoding DNS payloads is fiddly; label is enough to explain |
| "Changes in when those actions occur" | Timing is compared at **phase granularity** (install vs use) plus relative timestamps shown in reports. No fine-grained timing diff | Phase change is the security-relevant signal the proposal describes |
| "Three to five selected packages" | Only **dependency-free** real packages, because the sandbox is offline and installs from a local tarball | Packages with dependency trees need an offline registry mirror (e.g. Verdaccio) — out of scope |
| "Python will organize these records" | Analysis runs on the host in Python; containers only run Node/npm/strace | Simple, testable without Docker |
| "Readable report" | Markdown is Must; HTML is Should (same content, self-contained, escaped) | HTML is nicer for the demo but Markdown is the fallback |
| "Permitted programs" | Per-phase allowlist of executable paths in the policy file | Simple and explainable |
| "Incomplete tests" | Completeness = both requested phases finished with exit 0 within time limits, traces present and parseable (unparsed ratio < 1%) | Objective, testable definition |
| "Consistency across repeated tests" | 5 repeats per scenario (3 if time is short — cut list) | Enough to show stability |
| "Package versions and test inputs recorded" | `manifest.json` per run with hashes and versions | Cheap and strong for reproducibility |
| "Advisory checks separately during preparation" | `packagescope prep` (needs internet) records audit JSON into `targets/advisories/`; scans read only recorded files | Demo works fully offline |

## 4. Out of scope (do not build)

| Item | Source |
|---|---|
| Automatic package discovery (scanning a project's whole dependency tree, parsing AI chat output) | Proposal |
| Live/real malware samples | Proposal (safety) |
| Automatic fixes / upgrade suggestions | Proposal |
| Other ecosystems (PyPI, RubyGems, Maven, …) | Proposal |
| Web dashboard / server UI (a static HTML report file is **not** a dashboard) | Proposal |
| LLM-based analysis or chat interface | Proposal ("Logging and rule checks will work without an LLM") |
| Packages with transitive dependencies; offline registry mirror | This plan (time) |
| eBPF/Falco/auditd/kernel-level monitoring, Windows package execution | This plan (time, platform) |
| Anti-evasion (sandbox detection, delayed triggers, input fuzzing) | Proposal acknowledges as limitation |
| Machine-learning classification | Not proposed; brief only "encourages" ML |
| Static code analysis of package source | Not proposed. Exception: a tiny *Could* item — report whether lifecycle scripts were added/removed between versions (read from `package.json`) |
| Publishing test packages to the npm registry | Never (safety) |

## 5. Cut list (apply in this order only if behind schedule)

Record each cut in `docs/plan/STATUS.md` and in the "Applied cuts" table below.

1. `scan --phases` option (install-only / use-only runs) — *Could*.
2. Lifecycle-script static diff in comparisons — *Could*.
3. PS-R5 exfiltration-chain correlation rule — *Should*.
4. CI job that runs Docker tests on GitHub Actions — *Should* (unit-test CI stays).
5. `minimist` package (keep `lodash` + `datefmt-demo`; still 2 real versions + 4 controlled) — only if its usage/audit causes trouble. Note: this drops to 2 packages, below the proposal's "three to five"; prefer cutting something else first.
6. JSON Schema files and schema-validation tests — *Should* (keep structural tests).
7. HTML report — *Should* (Markdown remains; present it in VS Code preview).
8. Repeat count from 5 to 3.

**Never cut:** sandbox isolation, install + use monitoring, PS-R1..R4, INCONCLUSIVE handling,
version comparison, advisory summary with UNAVAILABLE state, JSON + Markdown reports, evaluation
metrics, security analysis document, demo script.

## 6. Additions beyond the proposal (professional hygiene)

These were not in the proposal but are expected of a formal project; they are cheap and included:
threat model, safety policy, requirements traceability, ADRs, risk register, CI (lint + unit
tests), JSON Schemas, CHANGELOG and semantic version tags, deterministic test-package builds,
per-run canary tokens, HTML output escaping (the report renders untrusted package output), a
`doctor` command for demo-day diagnostics, pre-generated fallback demo outputs, and a viva Q&A sheet.

## 7. Applied cuts and scope changes (log)

| Date | Change | Reason | Approved by |
|---|---|---|---|
| — | — | — | — |
