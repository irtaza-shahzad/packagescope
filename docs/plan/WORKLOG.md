# Work Log (append-only)

Newest entry at the **bottom**. Never rewrite past entries; add a correction entry instead.
Every agent session ends with an entry (AGENTS.md §9).

## Entry template

```markdown
### YYYY-MM-DD HH:MM (UTC+5) — Phase <n> — <agent/model or "owner">

**Goal of session:** ...

**Done:**
- ...

**Files changed:** `path/a.py`, `path/b.md`

**Tests / checks run (paste summary lines):**
- `pytest` -> `42 passed, 3 skipped in 2.1s`
- `pytest --docker -k p1` -> `6 passed in 48s`
- `ruff check .` -> `All checks passed!`

**Decisions / spec changes:** ... (link ADRs)

**Open issues / risks:** ...

**Next step:** ...
```

---

### 2026-11-25 09:30 (UTC+5) — Planning — planning agent

**Goal of session:** Turn the approved proposal into a complete, agent-ready project plan.

**Done:**
- Read `docs/course/project-proposal.pdf` and `term-project-brief.docx`; created verbatim Markdown transcripts.
- Moved the original course files into `docs/course/` (renamed `project-proposal.pdf`, `term-project-brief.docx`).
- Wrote PRD, scope decisions, requirements, traceability, architecture and specs (sandbox, rules, data contracts, CLI, target packages, layout), ADR-0001..0007, roadmap, status, risks, phase files 0–8, test strategy, evaluation plan, threat model, safety policy, security-analysis skeleton, demo script, viva Q&A, submission checklist, glossary, root README, AGENTS.md, CHANGELOG, git config files, PR template.

**Files changed:** all files under `docs/`, plus `README.md`, `AGENTS.md`, `CHANGELOG.md`, `.gitignore`, `.gitattributes`, `.editorconfig`, `.github/pull_request_template.md`.

**Tests / checks run:** none (no code yet).

**Decisions / spec changes:** ADR-0001..0007 accepted as design baseline.

**Open issues / risks:** strace permissions under Docker Desktop are unverified (R-01); npm offline behaviour unverified (R-02). Both are Phase 1 verification items.

**Next step:** Owner creates the GitHub repo; agent starts Phase 0.
