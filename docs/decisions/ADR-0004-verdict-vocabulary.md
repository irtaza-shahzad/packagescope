# ADR-0004: Verdict vocabulary that never says "safe"

- **Status:** Accepted
- **Date:** 2026-11-25
- **Phase:** 3

## Context

Proposal: "it will not automatically certify packages as safe", "A failed test must never appear
as a clean result", "An uneventful run will mean only that no rule violation was observed in that
completed test."

## Decision

Three verdicts with fixed texts (DETECTION-RULES §6): `REVIEW_REQUIRED`,
`NO_VIOLATIONS_OBSERVED`, `INCONCLUSIVE`. Completeness (`complete`/`incomplete`/`partial`) is a
separate field. `NO_VIOLATIONS_OBSERVED` is only possible when completeness is `complete`.
Exit codes 1 / 0 / 3. The words "safe", "clean", "secure" are never used as verdicts.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| PASS / FAIL | Familiar | "PASS" reads as certification |
| Risk score 0–100 | Looks sophisticated | False precision; hard to justify with 4 rules |

## Consequences

- Tests enforce the invariants (T-P3-08/09, T-P6-04).
- Reports always carry the disclaimer and coverage section.
