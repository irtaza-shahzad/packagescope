# Security Analysis — PackageScope

> **Course deliverable** ("security analysis: discussion on your findings/results/performance/
> lessons"). Skeleton created during planning; sections marked _TBD_ are filled in Phase 7 (results)
> and Phase 8 (discussion). **Every number must be copied from `evaluation/results/final/` and
> cite the file.** Do not round differently from `summary.md`.

| Field | Value |
|---|---|
| Tool version | _TBD (v1.0.0)_ |
| Evaluation run | _TBD (`evaluation/results/final/`, date, git commit)_ |
| Environment | _TBD (Windows 10, Docker Desktop version, image ID, node/npm/strace versions)_ |

## 1. Summary

_TBD: 5–8 sentences. What PackageScope does, what the evaluation showed (detection, false alarms,
consistency, time), the key insight (install-only review misses use-time behaviour), and the main
limitations._

## 2. Problem and security goals

- Supply-chain risk of AI-suggested/accepted npm packages (known vulnerabilities vs. malicious
  behaviour; install-time vs use-time).
- Goals G1–G5 (PRD §4) and the honesty principle: never certify safety; incomplete ≠ clean.

## 3. Approach

_TBD (short; link ARCHITECTURE.md):_ recorded advisories; sandboxed dynamic analysis with strace;
canary secrets + local collector (attempt vs delivery); four rules; completeness model;
signature-based version comparison.

## 4. Experimental setup

_TBD:_ scenarios (EVALUATION-PLAN §1), ground truth derivation, number of repeats, machine,
procedure, frozen policy hash.

## 5. Results

### 5.1 Detection of introduced actions (S2, S3)
_TBD table: expected finding → detected k/N._

### 5.2 Why install-only review is insufficient (S3 / C2)
_TBD: S3 install-phase findings (expected 0) vs use-phase findings; C2 comparison headline;
excerpt from the C2 report with evidence lines._

### 5.3 False alarms (S1, R1–R4)
_TBD._

### 5.4 Incomplete runs (S4, S4b)
_TBD: verdicts, reasons, confirmation that no run was reported as clean._

### 5.5 Consistency across repeated runs
_TBD._

### 5.6 Network attempts vs confirmed delivery
_TBD table: endpoint, attempts, outcome, delivery, canary delivered._

### 5.7 Advisory summary accuracy
_TBD: per R-scenario, summary vs raw `metadata.vulnerabilities`; advisory list snapshot date._

### 5.8 Version comparison (C1–C4)
_TBD._

### 5.9 Performance
_TBD timing table (install, use, analysis, total; mean/median/min/max/stdev); strace overhead
discussion; Docker Desktop overhead._

## 6. Security of PackageScope itself

_TBD: summarize THREAT-MODEL part B — sandbox controls, residual risks (esp. T5 trace tampering
by package code running as the same user, T11 evasion), any fallback flags used (ADR-0001)._

## 7. Limitations

At minimum discuss (from the proposal and the threat model):
- Results apply only to the selected packages and **exercised functions**.
- A vulnerability may not produce visible suspicious behaviour.
- Harmful code may wait, check the environment, or need different inputs (time bombs,
  CI-only triggers, sandbox detection, ptrace detection).
- Only dependency-free packages (offline sandbox, no registry mirror).
- Controlled packages were authored with knowledge of the rules (evaluation circularity).
- Selected syscalls only; no payload inspection of writes; DNS names not decoded.
- Advisory data is a snapshot (recorded date).
- Single machine, small sample.
- "No rule violations observed" is not "safe".

## 8. Lessons learned

_TBD (owner's voice): technical (strace in containers, npm noise, normalization for
reproducibility), security (honest reporting, untrusted data flowing back into reports), process
(agent-driven development with phase gates)._

## 9. Future work

_TBD:_ offline registry mirror for dependency trees; multiple usage scripts / input fuzzing;
time-shifting to trigger delayed payloads; eBPF-based monitoring; trace integrity (separate tracer
user/container); DNS query decoding; CI integration; static diff of package contents.

## 10. AI assistance disclosure

_TBD (owner decision D4):_ how AI coding agents were used, how outputs were verified (phase gates,
tests, manual verification), and which parts the owner wrote/decided.

## References

1. Socket Research Team. *Jscrambler npm Package Compromised in Supply Chain Attack.* <https://socket.dev/blog/jscrambler-supply-chain-attack>
2. npm Documentation. *npm audit.* <https://docs.npmjs.com/cli/npm-audit/>
3. strace(1) manual. <https://man7.org/linux/man-pages/man1/strace.1.html>
4. Docker documentation — networking (`--internal`), security (capabilities, seccomp). <https://docs.docker.com/>
