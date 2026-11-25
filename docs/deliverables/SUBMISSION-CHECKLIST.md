# Submission Checklist (due Sun 29 Nov 2026, Google Classroom)

Tick every item before submitting. Items map to the course brief (B#) and the proposal's promised
deliverables (P31 in TRACEABILITY.md).

## Course brief deliverables

- [ ] **Source code** (B2) — repository at tag `v1.0.0`; all tests pass on that commit
- [ ] **Instructions on how to run** (B3) — `README.md` quick start + `docs/guides/SETUP.md` + `docs/guides/USAGE.md`
- [ ] **Architecture documentation** (B4) — `docs/architecture/ARCHITECTURE.md` (as built) + specs + ADRs
- [ ] **Security analysis** (B5) — `docs/security/SECURITY-ANALYSIS.md` complete; no `_TBD_` left
- [ ] Project details added to the course **Google Sheet** (B7)

## Proposal-promised deliverables

- [ ] Controlled test packages (`targets/controlled/`)
- [ ] Readable reports (Markdown + HTML) and machine-readable reports (JSON) — samples in `docs/demo/fallback/`
- [ ] Setup instructions (above)
- [ ] Evaluation results (`evaluation/results/final/`)

## Quality gates

- [ ] `pytest --docker` passes (paste summary into WORKLOG)
- [ ] `ruff check .` and `ruff format --check .` clean
- [ ] GitHub Actions CI green on `main`
- [ ] Fresh-clone rehearsal done (T-P8-03) and offline rehearsal done (T-P8-04)
- [ ] Fallback demo works with Docker stopped (T-P8-05)
- [ ] `TRACEABILITY.md` Status column complete; every Must requirement `done` or justified `cut`
- [ ] `STATUS.md` shows all phases Done; CHANGELOG has `[1.0.0]`; version strings are `1.0.0`
- [ ] No secrets, no `.venv/`, no `runs/`, no `targets/dist/` in the repo or archive
- [ ] `LICENSE` present (owner decision D3)
- [ ] AI assistance disclosure written (owner decision D4)

## Submission package

- [ ] Archive: `git archive --format=zip --output PackageScope-v1.0.0.zip v1.0.0` (excludes untracked files automatically)
- [ ] Optional single PDF "Project Report" (README + SETUP + USAGE + ARCHITECTURE + SECURITY-ANALYSIS) — e.g. print-to-PDF from VS Code Markdown preview
- [ ] GitHub repo link included in the Classroom submission (make it visible to the instructor if private)
- [ ] Submitted on Google Classroom; confirmation screenshot saved

## Demo readiness (evaluation from 30 Nov)

- [ ] `DEMO-SCRIPT.md` rehearsed twice, ≤ 8 minutes
- [ ] `VIVA-QA.md` answers reviewed and personalized
- [ ] Sandbox image built on the demo laptop; `doctor` PASS the day before
- [ ] Screen recording of a successful demo saved locally
