# PackageScope

**Uncovering hidden risks in npm dependencies.**
CS3002 Information Security — Term Project (Fall 2026) — Irtaza Shahzad (23L-0959, BCS-7K)

> **Status:** version 1.0.0 release candidate. See the
> [project status](docs/plan/STATUS.md) for the current review and release gate.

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

## Quick start

On Windows 10/11, install Python 3.11+, Docker Desktop with WSL2, and Node/npm for preparation.
Start Docker Desktop. From the repository root in PowerShell:

```powershell
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
packagescope --version
packagescope env build
packagescope env up
packagescope prep              # requires internet for registry metadata and audit snapshots
packagescope doctor
packagescope advisory lodash@4.17.20   # reads the recorded audit snapshot offline
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.1.0
packagescope scan datefmt-demo@1.3.0 --use-timeout 10
```

Run activation separately after `setup.ps1`; a script cannot keep its environment active in the
calling terminal. After preparation, scans use the offline internal Docker network. Only
prepared package tarballs run, and only inside the sandbox. See the [setup guide](docs/guides/SETUP.md)
for prerequisites and troubleshooting and the [usage guide](docs/guides/USAGE.md) for every
command, report interpretation and exit codes.

`scan` and `compare` write JSON, Markdown and standalone HTML by default; `--format json`
keeps only the JSON output. Start with `report.html` or `comparison.html` in the printed run
directory. The [offline fallback report set](docs/demo/fallback/README.md) has S1–S4, R1 and
C1–C3 examples plus the accepted [evaluation summary](evaluation/results/final/summary.md).

For the in-class demo, run `.\scripts\demo.ps1 -Preflight` before presenting, then
`.\scripts\demo.ps1`. Use `-Fallback` to open the committed reports if Docker is unavailable.
The [as-built architecture](docs/architecture/ARCHITECTURE.md) and
[Security Analysis](docs/security/SECURITY-ANALYSIS.md) explain the design, measured results and
limits of the conclusions.

## Example reports

The [annotated S2 report](docs/guides/USAGE.md#read-a-report) shows the verdict, advisory
availability, finding table and expandable raw evidence. The C1 comparison shows which actions
appeared when `datefmt-demo` changed from 1.0.0 to 1.1.0. Both images were captured from the
committed HTML examples in Microsoft Edge.

![Annotated PackageScope S2 report](docs/guides/s2-report-annotated.png)

![PackageScope C1 version comparison](docs/guides/c1-comparison.png)

## For AI coding agents

Start with [`docs/plan/STATUS.md`](docs/plan/STATUS.md), then [`AGENTS.md`](AGENTS.md).

## References

1. Socket Research Team. *Jscrambler npm Package Compromised in Supply Chain Attack.* <https://socket.dev/blog/jscrambler-supply-chain-attack>
2. npm Documentation. *npm audit.* <https://docs.npmjs.com/cli/npm-audit/>
