# Submission Checklist (due Sun 29 Nov 2026, Google Classroom)

Tick every item before submitting. Items map to the course brief (B#) and the proposal's promised
deliverables (P31 in TRACEABILITY.md).

## Course brief deliverables

- [x] **Source code** (B2) — repository at tag `v1.0.0`; full Docker suite passed on the same release code and CI passed on the tagged commit
- [x] **Instructions on how to run** (B3) — `README.md` quick start + `docs/guides/SETUP.md` + `docs/guides/USAGE.md`
- [x] **Architecture documentation** (B4) — `docs/architecture/ARCHITECTURE.md` (as built) + specs + ADRs
- [x] **Security analysis** (B5) — `docs/security/SECURITY-ANALYSIS.md` complete; no `_TBD_` left
- [ ] Project details added to the course **Google Sheet** (B7)

## Proposal-promised deliverables

- [x] Controlled test packages (`targets/controlled/`)
- [x] Readable reports (Markdown + HTML) and machine-readable reports (JSON) — samples in `docs/demo/fallback/`
- [x] Setup instructions (above)
- [x] Evaluation results (`evaluation/results/final/`)

## Quality gates

- [x] `pytest --docker` passes on final documentation/image state (330 passed in 313.96 s; see WORKLOG)
- [x] `ruff check .` and `ruff format --check .` clean
- [x] GitHub Actions CI green on `main` release merge `6cfbb74`
- [x] Fresh-clone rehearsal done (T-P8-03); registry-unavailable rehearsal done with Wi-Fi on (revised T-P8-04)
- [x] Fallback demo works with Docker stopped (T-P8-05; nine files opened with `Start-Process`; Docker restarted)
- [x] `TRACEABILITY.md` Status column complete; implementation Must requirements `done`; owner submission/evaluation rows explicitly `partial`
- [x] `STATUS.md` shows all phases Done; CHANGELOG has `[1.0.0]`; version strings are `1.0.0`
- [x] GitGuardian green; no `.venv/`, `runs/`, or `targets/dist/` among tracked files or in the candidate archive
## Submission package

- [x] Archive: `runs/PackageScope-v1.0.0.zip` from `v1.0.0` (552 entries, 2,060,400 bytes; excluded paths checked)
- [ ] Optional single PDF "Project Report" (README + SETUP + USAGE + ARCHITECTURE + SECURITY-ANALYSIS) — e.g. print-to-PDF from VS Code Markdown preview
- [ ] GitHub repo link included in the Classroom submission (make it visible to the instructor if private)
- [ ] Submitted on Google Classroom; confirmation screenshot saved

## Demo readiness (evaluation from 30 Nov)

- [x] `DEMO-SCRIPT.md` rehearsed twice, ≤ 8 minutes (107.99 s CLI rehearsal; 169.14 s with real Edge openings)
- [ ] `VIVA-QA.md` answers reviewed and personalized
- [ ] Sandbox image built on the demo laptop; `doctor` PASS the day before
- [ ] Screen recording of a successful demo saved locally
- [ ] Owner repeats the fresh-clone setup and demo before the in-person evaluation
