# ADR-0007: Version comparison by normalized action signatures at phase granularity

- **Status:** Accepted
- **Date:** 2026-11-25
- **Phase:** 4

## Context

Proposal: "Highlight newly observed actions and changes in when those actions occur." Raw traces
differ run to run (PIDs, timestamps, fds, IPs, npm temp names), so line diffs are useless.

## Decision

- Each observed action has a phase-independent signature `<category>:<action>:<target>` with
  normalized targets (DATA-CONTRACTS §3–4).
- For each signature, compare the **set of phases** it appeared in: only-new → `added`; only-old
  → `removed` (or `not_observed_incomplete`); both with different phase sets → `phase_changed`.
- Only rule-relevant categories (all exec, all network, sensitive files) plus notable files (Should)
  participate; noise is excluded by the policy's `noise.file_prefixes`.
- Relative timestamps are shown but not diffed.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Diff raw traces | Trivial | Thousands of irrelevant differences |
| Fine-grained timing diff | More detail | Noisy; not needed to show the install-vs-use point |

## Consequences

- Consistency across repeated runs depends on good normalization (tested in Phase 2 and 7).
