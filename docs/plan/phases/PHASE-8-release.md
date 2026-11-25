# Phase 8 — Documentation, Demo Hardening and Release

| Field | Value |
|---|---|
| Milestone at exit | **M5 Release** → tag `v1.0.0` |
| Day / effort | D4 Sat afternoon–evening, ~5 h |
| Branch | `phase/8-release` |
| Depends on | Phase 7 |

## Goal

Everything the course requires (source code, run instructions, architecture documentation,
security analysis) and everything the proposal promised (controlled test packages, readable and
machine-readable reports, setup instructions) is complete, accurate and rehearsed. The demo runs
reliably on the owner's laptop, online or offline, with a fallback.

## Read before starting

`docs/deliverables/SUBMISSION-CHECKLIST.md`, `docs/demo/DEMO-SCRIPT.md`,
`docs/security/SECURITY-ANALYSIS.md`, `docs/course/TERM-PROJECT-BRIEF.md` ("Final deliverables").

## Tasks

- [ ] **P8.1 `docs/guides/SETUP.md`** — prerequisites (Windows 10/11, Docker Desktop + WSL2,
  Python ≥ 3.11, Node/npm only for prep), clone, `scripts/setup.ps1`, `env build`, `prep`,
  `doctor`, troubleshooting table (Docker not running, execution policy, CRLF, strace permission,
  ports), offline operation notes.
- [ ] **P8.2 `docs/guides/USAGE.md`** — every command with examples and real console output,
  how to read a report (annotated screenshot), exit codes, adding a new dependency-free package
  to the catalog (steps + safety checks), policy customization.
- [ ] **P8.3 `ARCHITECTURE.md` as-built** — update diagrams, module table and any deviations;
  link ADRs; mark the header "as built (v1.0.0)".
- [ ] **P8.4 `SECURITY-ANALYSIS.md` complete** — all sections, numbers from
  `evaluation/results/final/`, limitations, evasion discussion, lessons learned, future work.
- [ ] **P8.5 `scripts/demo.ps1`** — runs the demo sequence from DEMO-SCRIPT with
  `Read-Host "Press Enter"` pauses, opens HTML reports with `Start-Process`, has `-Fallback` switch
  that opens pre-generated reports from `docs/demo/fallback/` instead of running Docker, and a
  `-Preflight` switch that runs `doctor` and warms up the image (one throwaway scan).
- [ ] **P8.6 Fallback** — refresh `docs/demo/fallback/` (HTML + MD + JSON for S1–S4, C1–C3, R1,
  plus `summary.md` of the evaluation). Optional: screen recording of a full demo (owner).
- [ ] **P8.7 Rehearsals** — (a) fresh clone into a **different path with spaces**, follow
  SETUP.md literally, run demo; (b) repeat with Wi-Fi **off** after prep. Record times and any
  doc fixes in WORKLOG.
- [ ] **P8.8 Release hygiene** — `LICENSE` (owner decision D3, default MIT), version `1.0.0` in
  `pyproject.toml` and `__init__.py`, CHANGELOG `[1.0.0]`, README final (status, quick start,
  screenshots, links), remove stubs/TODOs that print "not implemented", ensure `--help` texts are
  accurate.
- [ ] **P8.9 Traceability** — fill Status column in `TRACEABILITY.md`; every Must requirement is
  `done` or explicitly `cut` with reason.
- [ ] **P8.10 Submission package** — follow SUBMISSION-CHECKLIST (archive without `.venv/`,
  `runs/`, `targets/dist/`; optional PDF export of README + SETUP + USAGE + ARCHITECTURE +
  SECURITY-ANALYSIS as one "Project Report").
- [ ] **P8.11** STATUS (all phases Done), WORKLOG, tag `v1.0.0` after owner approval.

## Required checks

| ID | Check | Pass condition |
|---|---|---|
| T-P8-01 | Full test suite | `pytest --docker` all pass on the release commit |
| T-P8-02 | Lint | `ruff check .`, `ruff format --check .` clean |
| T-P8-03 | Fresh-clone rehearsal (online) | SETUP.md followed verbatim → demo completes; no undocumented step |
| T-P8-04 | Offline rehearsal | With network disabled after prep: `doctor` PASS, demo completes |
| T-P8-05 | Fallback rehearsal | `scripts/demo.ps1 -Fallback` opens all reports with Docker stopped |
| T-P8-06 | Docs accuracy | Every command in SETUP/USAGE/DEMO-SCRIPT executed once and output matches |
| T-P8-07 | Numbers integrity | Every number in SECURITY-ANALYSIS traced to `evaluation/results/final/` |
| T-P8-08 | Submission checklist | All items ticked |
| T-P8-09 | Demo timing | Full demo ≤ 8 minutes; preflight ≤ 2 minutes |

## Exit gate

All checks above pass and the owner approves → tag `v1.0.0`, push tag, submit.

**Delivery (all phases):** every task was committed after its checks ([GIT-WORKFLOW](../GIT-WORKFLOW.md) §2) and pushed to `phase/8-release`; the PR `phase/8-release` -> `main` is marked ready with the template filled and Level C outputs pasted; the phase is Done only after the owner merges it (merge commit) and the milestone tag is pushed.

## Reviewer verification (owner)

Do rehearsal (a) yourself, not the agent, at least once. Time it. Read SECURITY-ANALYSIS end to
end — you must be able to defend every claim in the viva (`docs/demo/VIVA-QA.md`).
