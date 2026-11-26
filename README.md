# PackageScope

**Uncovering hidden risks in npm dependencies.**
CS3002 Information Security — Term Project (Fall 2026) — Irtaza Shahzad (23L-0959, BCS-7K)

> **Status:** under development. See [`docs/plan/STATUS.md`](docs/plan/STATUS.md) for live progress.
> Setup and usage instructions will be finalized in Phase 8 (`docs/guides/`).

---

## What it does

AI coding assistants and developers routinely add npm packages without checking them. PackageScope
helps a reviewer decide whether to **investigate or reject** a package or an update by combining:

1. **Known warnings** — a summary of a recorded `npm audit` report, with an explicit
   "unavailable" state when no advisory data exists.
2. **Observed behaviour** — the package is installed and exercised by a short usage script inside
   an isolated, offline Docker container while `strace` records file access, launched programs and
   network attempts. Fake canary secrets and a local collector server reveal credential theft and
   confirm delivery.
3. **Version comparison** — newly observed actions, removed actions, and actions that moved
   between installation and use.
4. **Explained findings** — simple security rules, evidence (exact trace lines), timing, and
   honest coverage notes. Incomplete tests are flagged as `INCONCLUSIVE`, never as clean.

PackageScope **does not certify packages as safe.** "No rule violations observed" means only that,
within the completed test, no rule fired.

## How it works (one picture)

```mermaid
flowchart LR
  subgraph Host["Windows host (Python CLI)"]
    CLI[packagescope CLI] --> ADV[Advisory summarizer<br/>recorded npm audit JSON]
    CLI --> RUN[Sandbox runner]
    RUN --> PARSE[strace parser] --> RULES[Rules engine] --> CMP[Version comparison] --> REP[Reports<br/>JSON / MD / HTML]
    ADV --> REP
  end
  subgraph Docker["Docker internal network (no internet)"]
    SBX[Sandbox container<br/>npm install + usage script<br/>under strace, fake secrets]
    COL[Local collector server]
    SBX -- HTTP attempts --> COL
  end
  RUN -- docker run --> SBX
  RUN -- docker run --> COL
```

## Repository map

| Path | Contents |
|---|---|
| `src/packagescope/` | Python package (CLI, sandbox runner, trace parser, rules, comparison, advisories, reports, evaluation) |
| `sandbox/` | Docker build context: sandbox image, harness script, local collector |
| `targets/` | Controlled test packages, vendored real packages, usage scripts, recorded advisories, catalog |
| `evaluation/` | Scenarios, ground truth, committed evaluation results |
| `tests/` | Unit, integration and end-to-end tests with fixtures |
| `scripts/` | PowerShell helpers (setup, demo) |
| `docs/` | All documentation — start at [`docs/README.md`](docs/README.md) |

## Quick start (to be finalized in Phase 8)

Requires Python 3.11+ and Docker Desktop. `scripts\setup.ps1` creates `.venv`, installs the
package with dev extras and activates it for the current session (if PowerShell blocks the
script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once).

```powershell
.\scripts\setup.ps1
packagescope --version
pytest -q                     # unit tests; add --docker for Docker-backed tests
packagescope doctor
packagescope env build
packagescope prep
packagescope advisory lodash@4.17.20   # reads the recorded audit snapshot offline
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.1.0
packagescope scan datefmt-demo@1.3.0 --use-timeout 10
packagescope report runs\YOUR-RUN-ID --format md,html  # replace with the printed run directory
```

`scan` and `compare` write JSON, Markdown and standalone HTML by default; `--format json`
keeps only the JSON output. Start with `report.html` or `comparison.html` in the printed run
directory. The [fallback report set](docs/demo/fallback/README.md) has S1–S4 and C1–C3 examples.

## For AI coding agents

Start with [`AGENTS.md`](AGENTS.md), then [`docs/plan/STATUS.md`](docs/plan/STATUS.md).

## References

1. Socket Research Team. *Jscrambler npm Package Compromised in Supply Chain Attack.* <https://socket.dev/blog/jscrambler-supply-chain-attack>
2. npm Documentation. *npm audit.* <https://docs.npmjs.com/cli/npm-audit/>
