# ADR-0005: npm audit recorded during preparation, read offline

- **Status:** Accepted
- **Date:** 2026-11-25
- **Phase:** 5

## Context

Proposal: "Known vulnerability warnings will come from npm audit during preparation" and
"Advisory checks will occur separately during preparation." The sandbox has no internet, and the
demo must not depend on classroom Wi-Fi.

## Decision

`packagescope prep` (host, internet) creates a temp project per real package version, generates a
lockfile with `npm install --package-lock-only --ignore-scripts`, runs `npm audit --json`, and
commits the raw output plus metadata to `targets/advisories/`. Scans only read these files.
Controlled packages are `registry: false` → `UNAVAILABLE (not_published)`.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Live `npm audit` per scan | Always current | Needs internet; non-reproducible; breaks offline demo |
| Query GitHub Advisory DB / OSV API | Richer | Not what the proposal promised; extra integration |

## Consequences

- Reports show `recorded_at`; results are a snapshot.
- Audit accuracy is verified by comparing summaries with the recorded raw JSON.
