# ADR-0006: Deterministic, guarded controlled test packages

- **Status:** Accepted
- **Date:** 2026-11-25
- **Phase:** 1

## Context

The proposal excludes live malware but needs packages that read fake credentials and send a test
value, at install time and at use time, plus an incomplete run.

## Decision

- One controlled package, `datefmt-demo`, with versions 1.0.0 (benign), 1.1.0 (install-time
  payload), 1.2.0 (use-time payload, identical payload file), 1.3.0 (hangs). Spec:
  TARGET-PACKAGES.md.
- Payload guard: acts only if `PACKAGESCOPE_SANDBOX=1` **and** `/etc/packagescope-sandbox` exists.
- Tarballs are built by Python `tarfile` with normalized metadata (no `npm pack` on the host, so
  no package scripts can run and hashes are reproducible).

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Real historical malicious packages | Realistic | Live malware — prohibited by proposal and safety policy |
| `npm pack` on host | Standard | Runs `prepack`/`prepare` scripts; non-deterministic mtimes |

## Consequences

- Hashes are stable across machines; consistency tests are meaningful.
- The guard is visible in the source; this is acceptable for a controlled test and is noted in the
  security analysis.
