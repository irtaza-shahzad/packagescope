# PackageScope Documentation Index

Reading order for a new contributor (human or AI agent): **1 → 2 → 3 → 4**, then whatever the
current phase file points to.

| # | Document | Purpose | Audience |
|---|---|---|---|
| 1 | [`plan/STATUS.md`](plan/STATUS.md) | Live progress tracker: current phase, gate status, next action | Everyone, every session |
| 2 | [`../AGENTS.md`](../AGENTS.md) | Agent operating manual: rules, conventions, protocols | Agents |
| 3 | [`product/PRD.md`](product/PRD.md) | Product requirements: problem, users, goals, success metrics | Everyone |
| 4 | [`plan/ROADMAP.md`](plan/ROADMAP.md) | 4-day schedule, milestones, phase dependencies, cut list | Everyone |

## Course material (source of truth, read-only)

| Document | Purpose |
|---|---|
| [`course/PROPOSAL.md`](course/PROPOSAL.md) | Transcript of the approved proposal ([PDF](course/project-proposal.pdf)) |
| [`course/TERM-PROJECT-BRIEF.md`](course/TERM-PROJECT-BRIEF.md) | Transcript of the course's term-project brief ([DOCX](course/term-project-brief.docx)) |

## Product and requirements

| Document | Purpose |
|---|---|
| [`product/PRD.md`](product/PRD.md) | Product requirements document |
| [`product/SCOPE.md`](product/SCOPE.md) | In scope / out of scope / simplified / cut decisions vs. the proposal |
| [`requirements/REQUIREMENTS.md`](requirements/REQUIREMENTS.md) | Numbered functional and non-functional requirements with priorities and acceptance criteria |
| [`requirements/TRACEABILITY.md`](requirements/TRACEABILITY.md) | Proposal statement → requirement → phase → test → evidence |

## Architecture and specifications (contracts for implementation)

| Document | Purpose |
|---|---|
| [`architecture/ARCHITECTURE.md`](architecture/ARCHITECTURE.md) | Components, data flow, sequence, trust boundaries |
| [`architecture/SANDBOX-SPEC.md`](architecture/SANDBOX-SPEC.md) | Docker image, network, harness, strace options, collector, canaries, limits |
| [`architecture/DETECTION-RULES.md`](architecture/DETECTION-RULES.md) | Rules PS-R1..R5, policy file, completeness and verdict logic |
| [`architecture/DATA-CONTRACTS.md`](architecture/DATA-CONTRACTS.md) | JSON formats: manifest, event, finding, report, comparison, advisory, catalog, ground truth |
| [`architecture/CLI-SPEC.md`](architecture/CLI-SPEC.md) | Commands, options, exit codes, console output |
| [`architecture/TARGET-PACKAGES.md`](architecture/TARGET-PACKAGES.md) | Controlled test packages, real packages, usage scripts, scenarios |
| [`architecture/REPOSITORY-LAYOUT.md`](architecture/REPOSITORY-LAYOUT.md) | Folder and file conventions |
| [`decisions/`](decisions/) | Architecture Decision Records (ADRs) |

## Plan and progress

| Document | Purpose |
|---|---|
| [`plan/ROADMAP.md`](plan/ROADMAP.md) | Timeline, milestones, dependencies, cut list |
| [`plan/STATUS.md`](plan/STATUS.md) | Live tracker (update every session) |
| [`plan/WORKLOG.md`](plan/WORKLOG.md) | Append-only session log |
| [`plan/RISKS.md`](plan/RISKS.md) | Risk register with mitigations |
| [`plan/GIT-WORKFLOW.md`](plan/GIT-WORKFLOW.md) | Branches, commit cadence, pre-commit checks, pull requests, merging, going back in time |
| [`plan/phases/`](plan/phases/) | One file per phase: tasks, tests, exit gate, reviewer checks |

## Testing and evaluation

| Document | Purpose |
|---|---|
| [`testing/TEST-STRATEGY.md`](testing/TEST-STRATEGY.md) | Test levels, tooling, fixtures, coverage, how to run |
| [`testing/EVALUATION-PLAN.md`](testing/EVALUATION-PLAN.md) | Scenarios, ground truth, metrics, procedure, result tables |

## Security

| Document | Purpose |
|---|---|
| [`security/THREAT-MODEL.md`](security/THREAT-MODEL.md) | Threats addressed by PackageScope and threats to PackageScope itself |
| [`security/SAFETY-POLICY.md`](security/SAFETY-POLICY.md) | Rules for handling packages and running the sandbox |
| [`security/SECURITY-ANALYSIS.md`](security/SECURITY-ANALYSIS.md) | **Deliverable:** findings, results, performance, limitations, lessons (filled in Phase 7–8) |

## Demo and submission

| Document | Purpose |
|---|---|
| [`demo/DEMO-SCRIPT.md`](demo/DEMO-SCRIPT.md) | Step-by-step in-class demo with fallback plan |
| [`demo/fallback/README.md`](demo/fallback/README.md) | Initial offline S1–S4 and C1–C3 report set; refresh in Phase 8 |
| [`demo/VIVA-QA.md`](demo/VIVA-QA.md) | Likely evaluator questions with prepared answers |
| [`deliverables/SUBMISSION-CHECKLIST.md`](deliverables/SUBMISSION-CHECKLIST.md) | Everything that must exist before submitting on 29 Nov |
| [`GLOSSARY.md`](GLOSSARY.md) | Terms used across the project |

## Created during the build (do not exist yet)

| Document | Created in | Purpose |
|---|---|---|
| `guides/SETUP.md` | Phase 8 | Installation and preparation instructions (course deliverable: "instructions on how to run") |
| `guides/USAGE.md` | Phase 8 | How to scan, compare, evaluate, read reports |
