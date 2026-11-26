# Phase 6 — Reports (JSON, Markdown, HTML)

| Field | Value |
|---|---|
| Milestone at exit | **M3 Feature complete** → tag `v0.3.0` |
| Day / effort | D3 Fri afternoon–evening, ~4 h |
| Branch | `phase/6-reports` |
| Depends on | Phases 3, 4, 5 |

## Goal

Readable reports that let a teacher, TA or developer see **what happened, when it happened and the
supporting evidence** in under two minutes, plus stable machine-readable JSON. Reports are a demo
centrepiece, so they must be clear — but correctness and honesty beat styling.

## Read before starting

`DATA-CONTRACTS.md` §6–9, `DETECTION-RULES.md` §6 (verdict texts), FR-RPT-* in
`REQUIREMENTS.md`, `THREAT-MODEL.md` (untrusted output).

## Tasks

- [x] **P6.1** Finalize `report.json` / `comparison.json` builders; deterministic ordering;
  `schemas/report.schema.json` and `schemas/comparison.schema.json` *(Should)*.
- [x] **P6.2** `report/markdown.py`: section order per DATA-CONTRACTS §9. Untrusted strings in
  inline code spans using a fence longer than any backtick run in the value; evidence in fenced
  blocks (fence length chosen the same way). Tables escape `|`.
- [x] **P6.3** `report/html.py` + `templates/report.html.j2`, `comparison.html.j2`:
  Jinja2 `Environment(autoescape=True)`; single file; inline CSS; **no JavaScript, no external
  URLs** (advisory links are plain `<a href>` with `rel="noreferrer"`, they are not fetched).
  Severity colours, verdict banner (red REVIEW_REQUIRED, amber INCONCLUSIVE, green-grey
  NO_VIOLATIONS_OBSERVED with the disclaimer right under it), timeline table, collapsible evidence
  via `<details>` (no JS needed).
- [ ] **P6.4** Comparison rendering: added / phase-changed / removed tables with phase badges,
  findings delta, advisory delta, links (relative paths) to both scan reports.
- [ ] **P6.5** `packagescope report <dir> [--format]` re-render command.
- [ ] **P6.6** Console output polish (CLI-SPEC example).
- [ ] **P6.7** Generate sample outputs for S1–S4, C1–C3 and commit them to
  `docs/demo/fallback/` (initial version; refreshed in Phase 8).
- [ ] **P6.8** Docs/STATUS/WORKLOG/CHANGELOG.

## Required tests

| ID | Level | File | Asserts |
|---|---|---|---|
| T-P6-01 | unit | `tests/unit/test_report_schema.py` | *(Should)* Fixture reports validate against schemas; a report missing `verdict` fails validation |
| T-P6-02 | unit | `test_markdown.py` | Golden-file test: rendering fixture S2 report equals `tests/fixtures/reports/S2.report.md` (update golden only intentionally) |
| T-P6-03 | unit | `test_markdown.py` | Every finding renders rule, severity, phase, `+t s`, target, process and evidence with `raw/<phase>.trace:<line>` |
| T-P6-04 | unit | `test_never_clean.py` | INCONCLUSIVE fixture (S4): banner present with each reason's text; output does **not** contain "No rule violations observed"; no format contains the words "safe"/"clean" as a verdict/headline (case-insensitive check on banner and headline elements) |
| T-P6-05 | unit | `test_markdown.py` / `test_html.py` | Coverage section and disclaimer present in MD and HTML for all fixtures |
| T-P6-06 | unit | `test_markdown.py` | Network attempts and confirmed deliveries appear in separate sections; S2 shows `203.0.113.10:80` as attempt without delivery and `collector:8080` with delivery |
| T-P6-07 | unit | `test_html.py` | HTML contains no `<script`, no `src="http`, no `<link rel="stylesheet" href="http` |
| T-P6-08 | unit | `test_html.py` | **XSS:** an event target / argv / collector body containing `<script>alert(1)</script>` and `"><img src=x onerror=alert(1)>` is rendered escaped |
| T-P6-09 | unit | `test_markdown.py` | Values containing backticks and `|` cannot break out of code spans/tables |
| T-P6-10 | unit | `test_report_cli.py` | `report <dir>` regenerates MD/HTML from JSON identical to the original render |
| T-P6-11 | unit | `test_report_determinism.py` | Building the report twice from the same inputs → byte-identical JSON except `generated_at` |
| T-P6-12 | unit | `test_comparison_render.py` | C1/C2/C3 fixtures render headline, verdict change, added/phase-changed tables |

## Exit gate

1. All tests pass; ruff clean.
2. Owner opens HTML reports for S2, S4 and C1 and confirms the 2-minute test (NFR-USE-02): verdict,
   riskiest finding and its evidence are found quickly.
3. Fallback samples committed.

**Delivery (all phases):** every task was committed after its checks ([GIT-WORKFLOW](../GIT-WORKFLOW.md) §2) and pushed to `phase/6-reports`; the PR `phase/6-reports` -> `main` is marked ready with the template filled and Level C outputs pasted; the phase is Done only after the owner merges it (merge commit) and the milestone tag is pushed.

## Reviewer verification (owner)

```powershell
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.1.0
Start-Process runs\compare-<...>\comparison.html
packagescope scan datefmt-demo@1.3.0 --use-timeout 10
Start-Process runs\<run>\report.html         # amber INCONCLUSIVE banner, reasons listed
packagescope report runs\<run> --format md   # re-render works
```

## Out of scope

Web server/dashboard, PDF export, charts requiring JavaScript.
