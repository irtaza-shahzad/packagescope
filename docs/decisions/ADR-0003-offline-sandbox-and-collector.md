# ADR-0003: Internal Docker network, per-run local collector, canary secrets

- **Status:** Accepted
- **Date:** 2026-11-25
- **Phase:** 1

## Context

The proposal requires fake secrets, a local test server, blocked internet access, and separate
reporting of network attempts vs delivery confirmed by the local server.

## Decision

- Sandbox and collector attach only to `packagescope-net`, created with `--internal` (no route to
  the internet; Docker's embedded DNS still resolves container aliases).
- A **fresh collector container per run** (alias `collector`, port 8080) writes every request to
  that run's `raw/collector/collector.jsonl`. No cross-run correlation needed.
- The harness plants a **per-run random canary** in fake credential files and unsets the canary
  env var before package code runs. If the canary reaches the collector, reading the file and
  delivering its contents are both proven.
- `strace` gives *attempts* (connect/send); the collector gives *delivery*. They are separate rules
  (PS-R2 vs PS-R4) and separate report sections.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| `--network none` | Strongest isolation | No local server possible; can't show delivery |
| Long-lived shared collector | Faster | Needs time-window correlation across runs; state leaks between runs |
| Static fake secrets | Simpler | Cannot prove which run leaked; weaker evidence |
| Transparent proxy / fake DNS for all hosts | Captures more | Complex; out of scope |

## Consequences

- Each run starts two containers (~1–2 s overhead) — acceptable.
- Attempts to real hosts by name fail at DNS; attempts by IP fail at routing. Both remain visible
  as PS-R2 attempts.
