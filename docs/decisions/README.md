# Architecture Decision Records

Short records of significant decisions, using the format in
[`ADR-0000-template.md`](ADR-0000-template.md). Statuses: `Proposed`, `Accepted`, `Superseded by
ADR-XXXX`. Never delete an ADR; supersede it.

| ADR | Title | Status |
|---|---|---|
| [0001](ADR-0001-strace-in-docker.md) | Behaviour monitoring with strace inside a Linux container | Accepted (verify in Phase 1) |
| [0002](ADR-0002-host-python-orchestrator.md) | Host-side Python orchestrator, stdlib first, Docker via CLI | Accepted |
| [0003](ADR-0003-offline-sandbox-and-collector.md) | Internal Docker network, per-run collector, canary secrets | Accepted |
| [0004](ADR-0004-verdict-vocabulary.md) | Verdict vocabulary that never says "safe" | Accepted |
| [0005](ADR-0005-recorded-advisories.md) | npm audit recorded during preparation, read offline | Accepted |
| [0006](ADR-0006-controlled-test-packages.md) | Deterministic, guarded controlled test packages | Accepted |
| [0007](ADR-0007-signature-based-comparison.md) | Version comparison by normalized action signatures | Accepted |
