# Product Requirements Document — PackageScope

| Field | Value |
|---|---|
| Product | PackageScope |
| Version of this document | 1.0 (25 Nov 2026) |
| Owner | Irtaza Shahzad (23L-0959) |
| Course | CS3002 Information Security, Fall 2026 |
| Source | [`../course/PROPOSAL.md`](../course/PROPOSAL.md) (approved proposal) |
| Related | [`SCOPE.md`](SCOPE.md), [`../requirements/REQUIREMENTS.md`](../requirements/REQUIREMENTS.md) |

---

## 1. Problem

Developers increasingly accept npm packages suggested by LLMs and AI coding agents, or let agents
install them, without checking source, version or security history. Two distinct risks follow:

1. **Known vulnerability risk** — the package version has a published advisory (e.g. prototype
   pollution, command injection).
2. **Behavioural risk** — the package (often after a compromised update) performs unexpected
   actions: reading credential files, launching programs, contacting remote servers. This can
   happen **at install time** (lifecycle scripts such as `postinstall`) or **only at use time**
   (when the application calls the package), as in the Jscrambler supply-chain compromise.

Existing advisory tools (`npm audit`) only cover risk 1, and only for already-reported issues.
Reviewing only installation misses use-time behaviour.

## 2. Product vision

A small, honest, evidence-first review tool. Given a package version (or an old/new pair), it
answers: *"What known warnings exist, what did this package actually do when installed and used in
a controlled environment, what changed compared with the previous version, and how complete was
the test?"* It supports a human decision to **investigate or reject**; it never certifies safety.

## 3. Users and use cases

| Persona | Need | Use case |
|---|---|---|
| Developer using AI assistants | Quick check before accepting an agent-suggested dependency | `packagescope scan <pkg>@<ver>` |
| Maintainer reviewing a dependency update | What does the update newly do? | `packagescope compare <pkg>@<old> <pkg>@<new>` |
| Security reviewer / evaluator (teacher, TA) | Evidence, reproducibility, metrics | HTML/MD reports, JSON output, `packagescope evaluate` |

## 4. Goals (mapped to proposal objectives)

| ID | Goal (proposal objective) | Measurable outcome |
|---|---|---|
| G1 | **Review known warnings** — summarize an existing npm audit report; state clearly when unavailable | Advisory section in every report; counts match original `npm audit` JSON exactly; explicit `UNAVAILABLE` state with reason |
| G2 | **Observe package behaviour** — record file access, launched programs, network attempts during install and use | Events with phase, timestamp, process and raw-trace evidence for both phases |
| G3 | **Compare versions** — highlight newly observed actions and changes in when they occur | Comparison report lists ADDED / REMOVED / PHASE_CHANGED actions and finding deltas |
| G4 | **Explain findings** — simple rules, evidence, identify incomplete tests; failed test never clean | Rules PS-R1..R4 (+R5); every finding cites trace lines; incomplete runs are `INCONCLUSIVE` |
| G5 | **Demonstrate and evaluate** — 4 controlled scenarios, metrics | Detection rate, false alarms, analysis time, consistency across 5 repeated runs, audit-summary accuracy |

## 5. Non-goals (from proposal, confirmed)

Automatic package discovery; live/real malware; automatic fixes; other ecosystems (PyPI, Maven,
…); web dashboard; LLM-based analysis; certifying packages as safe; Windows/macOS package
execution. See [`SCOPE.md`](SCOPE.md) for simplifications.

## 6. Key features

| Feature | Priority | Description |
|---|---|---|
| F1 Isolated sandbox | Must | Docker container on an internal (no-internet) network, non-root, resource and time limits, fake canary secrets, fresh per run |
| F2 Behaviour monitoring | Must | `strace -f` over selected syscalls during `npm install` (install phase) and the usage script (use phase) |
| F3 Local collector | Must | Local HTTP test server that records received requests, giving "delivery confirmed" evidence separate from "attempt" |
| F4 Rules engine | Must | Sensitive-file access, network attempts, unexpected programs, confirmed delivery; policy in a TOML file |
| F5 Completeness and verdict | Must | Phase statuses, incompleteness reasons, verdict vocabulary that never says "safe" |
| F6 Version comparison | Must | Signature-based diff across versions with phase awareness |
| F7 Advisory summary | Must | Summarize recorded `npm audit --json`; `UNAVAILABLE` handling |
| F8 Reports | Must (JSON, MD) / Should (HTML) | Machine-readable JSON plus readable Markdown and self-contained HTML |
| F9 CLI | Must | `doctor`, `env`, `prep`, `list`, `scan`, `compare`, `report`, `evaluate` |
| F10 Evaluation harness | Must | Runs scenarios N times, computes metrics against ground truth |
| F11 Reproducibility manifest | Must | Package hash, usage script hash, image ID, tool versions, limits, policy hash, timestamps |
| F12 Demo script | Must | One PowerShell script for the in-class demo plus fallback outputs |

## 7. Core scenarios (the four controlled test scenarios from the proposal)

| ID | Scenario | Package | Expected result |
|---|---|---|---|
| S1 | Permitted activity | `datefmt-demo@1.0.0` | `NO_VIOLATIONS_OBSERVED`, complete |
| S2 | Suspicious activity during installation | `datefmt-demo@1.1.0` | `REVIEW_REQUIRED`; findings only in install phase |
| S3 | Suspicious activity during use | `datefmt-demo@1.2.0` | `REVIEW_REQUIRED`; install phase clean, findings only in use phase |
| S4 | Incomplete run | `datefmt-demo@1.3.0` | `INCONCLUSIVE` (use phase times out); never shown as clean |

Plus real packages for advisory realism and false-alarm measurement: `lodash@4.17.20/4.17.21`,
`minimist@1.2.5/1.2.8` (details in [`../architecture/TARGET-PACKAGES.md`](../architecture/TARGET-PACKAGES.md)).

Headline demos:
- **C1** `compare datefmt-demo@1.0.0 datefmt-demo@1.1.0` — the update reads a fake credentials
  file during installation and delivers a test value to the local server; the earlier version did not.
- **C2** `compare datefmt-demo@1.0.0 datefmt-demo@1.2.0` — installation looks unchanged; the same
  action happens only when the package is used. Shows why install-only review misses behaviour.

## 8. Success metrics (targets for evaluation)

| Metric | Target |
|---|---|
| Detection of introduced actions (S2, S3) | 100% of ground-truth findings detected in each of 5 runs |
| False alarms on benign targets (S1, lodash, minimist) | 0 findings |
| Unexpected extra findings on malicious scenarios | 0 (beyond ground truth) |
| Incomplete-run handling (S4 + injected failures) | 100% reported `INCONCLUSIVE`; 0 reported clean |
| Consistency across 5 repeated runs | Identical finding signatures and verdicts (100%) |
| Advisory summary accuracy | Severity counts equal `npm audit` metadata exactly; all advisories listed |
| Analysis time | Reported (mean, median, min, max per phase); goal < 60 s per scan on owner's laptop |
| Attempt vs delivery | Reported separately for every network finding |

## 9. Constraints

- 4 calendar days of build time; submission Sun 29 Nov 2026; demo from 30 Nov.
- Windows 10 host with Docker Desktop + WSL2; packages execute only in Linux containers.
- Must work offline at demo time (advisories recorded during preparation; image prebuilt).
- Individual project; code largely produced by AI coding agents and verified by the owner.

## 10. Assumptions

- Docker Desktop allows `strace` (ptrace of child processes) inside a container with the default
  seccomp profile; fallback documented in `RISKS.md`.
- Selected real packages have no runtime dependencies, so they install offline from a local tarball.
- `npm install` of a local tarball runs dependency lifecycle scripts (npm 10 default).

## 11. Release criteria (v1.0.0)

All Must requirements implemented and tested; evaluation run committed; S1–S4 and C1–C2 behave as
specified; docs (setup, usage, architecture, security analysis) complete; demo rehearsed twice on a
fresh clone; submission checklist complete.
