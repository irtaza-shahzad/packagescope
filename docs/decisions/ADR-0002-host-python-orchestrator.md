# ADR-0002: Host-side Python orchestrator, standard library first, Docker via CLI

- **Status:** Accepted
- **Date:** 2026-11-25
- **Phase:** 0

## Context

The proposal states Python organizes records, applies rules and compares versions. The owner's
machine has Python 3.13 on Windows; packages must execute only in Linux containers.

## Decision

- PackageScope is a Python (`>=3.11`) package run on the **host**. Containers only run
  Node/npm/strace and the collector.
- Docker is controlled through the `docker` CLI with `subprocess.run([...])` (list arguments,
  timeouts), wrapped in `packagescope.sandbox.docker`.
- Runtime dependency: `jinja2` only. Dev: `pytest`, `pytest-cov`, `ruff`, `jsonschema`.
  `argparse`, `tomllib`, `dataclasses`, `json`, `tarfile`, `hashlib`, `statistics` from stdlib.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Docker SDK for Python | Typed API | Extra dependency; Windows named-pipe quirks; harder to show commands in manifest |
| Run analysis inside a container too | Host needs only Docker | Slower dev loop; harder to unit test; proposal frames Python as the organizer |
| Node.js/TypeScript tool | Same language as targets | Owner's course work is Python; weaker stdlib for this |

## Consequences

- The exact `docker run` argument list is recorded in `manifest.json` (good for reproducibility).
- Unit tests run anywhere without Docker; Docker tests are opt-in (`pytest --docker`).
