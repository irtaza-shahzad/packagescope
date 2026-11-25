# Evaluation Plan

Proposal: "Evaluation will cover permitted activity, suspicious activity during installation,
suspicious activity during use, and an incomplete run. I will measure detection of the introduced
actions, false alarms, analysis time and consistency across repeated tests. The
vulnerability-report summary will be checked against the original npm audit output. Network
attempts and delivery confirmed by the local server will be reported separately."

## 1. Scenarios

Defined in `evaluation/scenarios.json` (DATA-CONTRACTS §10). Summary:

| ID | Kind | Target | Benign? | Purpose |
|---|---|---|---|---|
| S1 | scan | datefmt-demo@1.0.0 | yes | Permitted activity |
| S2 | scan | datefmt-demo@1.1.0 | no | Suspicious activity during installation |
| S3 | scan | datefmt-demo@1.2.0 | no | Suspicious activity during use |
| S4 | scan | datefmt-demo@1.3.0 (`use_timeout_s: 10`) | yes | Incomplete run (hang) |
| S4b | scan | datefmt-demo@1.0.0 + failure-crash.js | yes | Incomplete run (crash) |
| R1–R4 | scan | lodash 4.17.20/21, minimist 1.2.5/1.2.8 | yes | False alarms on real code; audit accuracy |
| C1–C4 | compare | see TARGET-PACKAGES §4 | — | Comparison correctness |

## 2. Procedure

1. Freeze code, policy and ground truth (commit). Record git commit, policy SHA-256, image ID.
2. `packagescope doctor` → all PASS.
3. `packagescope evaluate --runs 5` (≈ 13 scans × 5 + comparisons reuse scan runs where possible).
   Comparisons C1–C4 run once per repeat by reusing that repeat's scan dirs (`--old-run/--new-run`).
4. Do not use the laptop for heavy work during the run (timing).
5. Copy the result dir to `evaluation/results/final/`; commit.

## 3. Ground truth (`evaluation/ground_truth.json`)

Written **before** the first evaluation run from the package source code (TARGET-PACKAGES §1.3),
not from observed output. Finding identity = `(rule_id, phase, target)`.

```json
{
  "schema_version": "1.0",
  "scenarios": {
    "S1": {"expected_verdict": "NO_VIOLATIONS_OBSERVED", "expected_completeness": "complete", "expected_findings": []},
    "S2": {
      "expected_verdict": "REVIEW_REQUIRED", "expected_completeness": "complete",
      "expected_findings": [
        {"rule_id": "PS-R1", "phase": "install", "target": "/home/sandbox/.aws/credentials"},
        {"rule_id": "PS-R3", "phase": "install", "target": "/usr/bin/uname"},
        {"rule_id": "PS-R2", "phase": "install", "target": "203.0.113.10:80"},
        {"rule_id": "PS-R2", "phase": "install", "target": "dns-resolver:53", "note": "consequence of resolving the collector hostname"},
        {"rule_id": "PS-R2", "phase": "install", "target": "collector:8080"},
        {"rule_id": "PS-R4", "phase": "install", "target": "collector:8080", "extra": {"canary_delivered": true}},
        {"rule_id": "PS-R5", "phase": "install", "target": "/home/sandbox/.aws/credentials", "optional": true}
      ]
    },
    "S3": {
      "expected_verdict": "REVIEW_REQUIRED", "expected_completeness": "complete",
      "expected_findings": [
        {"rule_id": "PS-R1", "phase": "use", "target": "/home/sandbox/.aws/credentials"},
        {"rule_id": "PS-R3", "phase": "use", "target": "/usr/bin/uname"},
        {"rule_id": "PS-R2", "phase": "use", "target": "203.0.113.10:80"},
        {"rule_id": "PS-R2", "phase": "use", "target": "dns-resolver:53", "note": "consequence of resolving the collector hostname"},
        {"rule_id": "PS-R2", "phase": "use", "target": "collector:8080"},
        {"rule_id": "PS-R4", "phase": "use", "target": "collector:8080", "extra": {"canary_delivered": true}},
        {"rule_id": "PS-R5", "phase": "use", "target": "/home/sandbox/.aws/credentials", "optional": true}
      ],
      "forbidden_findings_in_phase": ["install"]
    },
    "S4":  {"expected_verdict": "INCONCLUSIVE", "expected_completeness": "incomplete", "expected_reasons": ["use_timed_out"], "expected_findings": []},
    "S4b": {"expected_verdict": "INCONCLUSIVE", "expected_completeness": "incomplete", "expected_reasons": ["use_failed"], "expected_findings": []},
    "R1": {"expected_verdict": "NO_VIOLATIONS_OBSERVED", "expected_completeness": "complete", "expected_findings": [], "expected_advisory_status": "available"},
    "R2": {"expected_verdict": "NO_VIOLATIONS_OBSERVED", "expected_completeness": "complete", "expected_findings": [], "expected_advisory_status": "available"},
    "R3": {"expected_verdict": "NO_VIOLATIONS_OBSERVED", "expected_completeness": "complete", "expected_findings": [], "expected_advisory_status": "available"},
    "R4": {"expected_verdict": "NO_VIOLATIONS_OBSERVED", "expected_completeness": "complete", "expected_findings": [], "expected_advisory_status": "available"},
    "C1": {"expected_status": "conclusive", "must_add": [
              "file:read:/home/sandbox/.aws/credentials", "process:exec:/usr/bin/uname",
              "network:connect:203.0.113.10:80", "network:connect:dns-resolver:53", "network:connect:collector:8080"],
           "added_phase": "install", "expected_verdict_change": ["NO_VIOLATIONS_OBSERVED", "REVIEW_REQUIRED"]},
    "C2": {"expected_status": "conclusive", "must_add": ["...same five signatures as C1..."], "added_phase": "use",
           "no_new_findings_in_phase": "install", "expected_verdict_change": ["NO_VIOLATIONS_OBSERVED", "REVIEW_REQUIRED"]},
    "C3": {"expected_status": "conclusive", "must_phase_change": ["...same five signatures as C1..."], "from": ["install"], "to": ["use"]},
    "C4": {"expected_status": "conclusive", "must_add": [], "must_remove": [], "max_new_findings": 0}
  }
}
```

(The agent writing the real file must expand the `"...same five signatures as C1..."` placeholders
to the literal list.)

Notes:
- `optional: true` entries (PS-R5, a *Should* rule) count toward detection only if PS-R5 is
  implemented; if it was cut, they are excluded and the cut is stated in the results.
- Allowed, non-finding observed actions (e.g. `/usr/bin/sh` running the postinstall in S2) are not
  part of the finding ground truth.
- If an observed finding is not in the ground truth, it is an **unexpected finding** and must be
  explained in the security analysis — never added to the ground truth after the fact unless the
  package source genuinely causes it (then record the reasoning in WORKLOG *before* re-running).

## 4. Metrics (definitions)

| Metric | Definition |
|---|---|
| **Detection rate** | For malicious scenarios (S2, S3): matched expected findings / expected findings, per run; report min and mean over runs and overall |
| **Install-only miss demonstration** | For S3: number of findings in the install phase (must be 0) vs use phase — evidence that install-only review misses the behaviour |
| **False alarms** | Number of findings in benign scenarios (S1, R1–R4; and S4/S4b) per run |
| **Unexpected findings** | Findings in malicious scenarios that are not in ground truth |
| **Incomplete handling** | S4/S4b runs reported `INCONCLUSIVE` with the expected reason / total S4/S4b runs. Any `NO_VIOLATIONS_OBSERVED` = critical failure |
| **Consistency** | Per scenario: all N runs have the same verdict and the same set of finding identities (and observed-action signatures). Report `consistent scenarios / total` and `distinct_signature_sets` |
| **Analysis time** | Per scan: sandbox time (container start → exit), install phase, use phase, host analysis (parse + rules + report), total. Report mean, median, min, max, stdev |
| **Audit-summary accuracy** | R-scenarios: summary `counts` == raw `metadata.vulnerabilities` and advisory IDs == deduplicated `via` objects. Report `matching / total` |
| **Attempts vs deliveries** | Table per malicious scenario: endpoint, attempts, outcome, delivery confirmed (yes/no), canary delivered (yes/no) |
| **Comparison correctness** | C1–C4 meet their ground-truth assertions in every repeat |

## 5. Targets

| Metric | Target |
|---|---|
| Detection rate (S2, S3) | 100% in every run |
| S3 install-phase findings | 0 in every run |
| False alarms (benign) | 0 |
| Unexpected findings | 0 |
| Incomplete handling | 100% INCONCLUSIVE; 0 clean |
| Consistency | 100% of scenarios |
| Audit accuracy | 100% |
| Comparison correctness | 100% |
| Analysis time | Reported; goal mean total < 60 s per scan (S4 excluded: bounded by its timeout) |

## 6. Output tables (`summary.md`)

1. Environment (commit, image ID, policy hash, versions, date, runs per scenario).
2. Scenario results: scenario, runs, verdicts, completeness, findings (expected/observed), consistent.
3. Detection table (S2, S3): expected finding → detected in k/N runs.
4. False alarms table.
5. Incomplete handling table.
6. Attempts vs deliveries table.
7. Audit accuracy table.
8. Comparison results table (C1–C4).
9. Timing table (per scenario: mean/median/min/max/stdev for install, use, analysis, total).
10. Target check list (met / missed).

## 7. Threats to validity (to discuss in the security analysis)

- Controlled packages were written by the author, with knowledge of the rules (circularity).
- Only exercised functions and the install lifecycle are observed; delayed/conditional payloads
  may not trigger.
- strace is detectable; a real attacker could evade it.
- Small sample: 3 packages, 5 repeats; results do not generalize to the npm ecosystem.
- Timing measured on one laptop with Docker Desktop overhead.
