# AGENTS.md — Operating Manual for AI Coding Agents

You are building **PackageScope**, a term project for CS3002 Information Security. A human
**project owner** reviews and tests everything you produce. This file tells you where you are, what
you may do, and how to hand off. Read it fully before touching code.

---

## 1. Mission in three sentences

PackageScope is a command-line security tool that helps a developer decide whether to trust an npm
package (or an update to it). It combines **recorded `npm audit` advisories** with **behaviour
observed by `strace` while the package is installed and used inside an isolated, offline Docker
container**, applies a small set of security rules, **compares two versions**, and produces readable
(Markdown/HTML) and machine-readable (JSON) reports with evidence. It never certifies a package as
"safe", and a failed or incomplete test must never look like a clean result.

## 2. Hard facts

| Fact | Value |
|---|---|
| Today / start | Wed 25 Nov 2026 |
| Build window | 4 days: Wed 25 – Sat 28 Nov |
| **Submission deadline** | **Sun 29 Nov 2026** (Google Classroom) — Sunday is buffer only |
| In-class evaluation (demo) | 30 Nov onwards |
| Marks | 8/10 code + evaluation, 1/10 written documentation |
| Author | Individual project (Irtaza Shahzad, 23L-0959, BCS-7K) |

## 3. First five minutes of every session (mandatory read order)

1. [`docs/plan/STATUS.md`](docs/plan/STATUS.md) — **where the project is right now**, the current
   phase, blockers and the exact next action. This is the single source of truth for progress.
2. This file (`AGENTS.md`).
3. The current phase file in [`docs/plan/phases/`](docs/plan/phases/) — your task list, required
   tests and exit gate.
4. The specs that the phase file lists under "Read before starting". The specs are **contracts**:
   - [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md)
   - [`docs/architecture/SANDBOX-SPEC.md`](docs/architecture/SANDBOX-SPEC.md)
   - [`docs/architecture/DETECTION-RULES.md`](docs/architecture/DETECTION-RULES.md)
   - [`docs/architecture/DATA-CONTRACTS.md`](docs/architecture/DATA-CONTRACTS.md)
   - [`docs/architecture/CLI-SPEC.md`](docs/architecture/CLI-SPEC.md)
   - [`docs/architecture/TARGET-PACKAGES.md`](docs/architecture/TARGET-PACKAGES.md)
   - [`docs/architecture/REPOSITORY-LAYOUT.md`](docs/architecture/REPOSITORY-LAYOUT.md)
5. The last 2–3 entries of [`docs/plan/WORKLOG.md`](docs/plan/WORKLOG.md) to see what the previous
   session did and left open.
6. [`docs/plan/GIT-WORKFLOW.md`](docs/plan/GIT-WORKFLOW.md) (once per agent): branch, commit,
   check and pull-request rules. Then run `git status` and `git log --oneline -5` to confirm you
   are on the phase branch and nothing is left uncommitted.

If you only have budget for a quick task, still read 1, 3 and the relevant spec.

## 4. Golden rules (non-negotiable)

1. **Work only on the current phase** named in `STATUS.md`. Do not start the next phase until the
   current phase's exit gate passes *and* `STATUS.md` records the owner's approval (or the owner
   tells you in chat to continue).
2. **Specs are contracts.** If an implementation needs a different field name, flag, path, exit
   code or rule, update the spec **in the same commit**, add an ADR in
   [`docs/decisions/`](docs/decisions/) if the change is architectural, and note it in `WORKLOG.md`.
   Never let code and specs silently drift.
3. **Respect scope.** [`docs/product/SCOPE.md`](docs/product/SCOPE.md) lists what is in, out, and
   deliberately cut. Do not add out-of-scope features (web dashboard, other ecosystems, automatic
   fixes, live malware, LLM integration, automatic package discovery). If you believe something
   must change, write it under "Proposed scope changes" in `STATUS.md` and ask.
4. **Safety first** ([`docs/security/SAFETY-POLICY.md`](docs/security/SAFETY-POLICY.md)):
   - Never execute target package code on the host. Never run `npm install <target>` on the host.
     On the host you may only run `npm pack <spec> --ignore-scripts`, `npm install
     --package-lock-only --ignore-scripts` and `npm audit --json`, and only inside a temporary
     preparation directory.
   - Never weaken sandbox flags (network, capabilities, limits, mounts) without an ADR.
   - Never mount the repository, the user's home directory, or the Docker socket into the sandbox.
   - Never use real credentials. Canary secrets are generated per run and are fake.
   - Never download or create real malware. Controlled test packages must keep their payload
     guard (see `TARGET-PACKAGES.md`).
5. **No false "clean".** Never use the word "safe" in output. An incomplete, failed, timed-out or
   unparseable run must produce verdict `INCONCLUSIVE` (or `REVIEW_REQUIRED` if findings exist),
   never `NO_VIOLATIONS_OBSERVED`. See `DETECTION-RULES.md` §5.
6. **Tests are part of the task.** Every module ships with unit tests. A phase is not done until
   all tests listed in its phase file exist and pass. Paste the test summary lines into the
   `WORKLOG.md` entry as evidence.
7. **Integrity.** Never edit ground truth, expected values, or thresholds to make an evaluation
   pass. Never invent numbers in documentation; every metric in `SECURITY-ANALYSIS.md` must come
   from a committed file under `evaluation/results/`. If a target is missed, report it honestly.
8. **Do not edit** anything in `docs/course/` (original proposal and course brief).
9. **Keep `main` green.** `ruff check .`, `ruff format --check .` and `pytest` must pass on every
   commit that lands on `main`.
10. **Commit often, only after checks, only via pull requests.** Commit after every completed
    task and at least every 60 minutes, push every commit, and never commit directly to `main`.
    Run the check level from [`docs/plan/GIT-WORKFLOW.md`](docs/plan/GIT-WORKFLOW.md) §2 before
    each commit. Merges are done by the owner as merge commits (no squash or rebase) so every task
    commit stays in history and we can go back to it.
11. **End-of-session protocol** (section 9) is mandatory, even if you are interrupted early.

## 5. Environment facts (owner's machine)

| Item | Value | Notes |
|---|---|---|
| OS | Windows 10 (19045) | Host never runs target packages |
| Shell | Windows PowerShell 5.1 | **`&&` is not supported** — use `;` or separate commands; use `$LASTEXITCODE` |
| Python | 3.13.5 (`python`) | Project requires `>=3.11`; venv at `.venv/` |
| Node / npm | v22.16.0 / 10.9.2 | Host Node is used **only** for `npm pack` / `npm audit` during prep |
| Docker | Docker Desktop 29.5.3, WSL2 backend | Must be running for sandbox work |
| Git | 2.43, Git Credential Manager | Remote `origin` = `github.com/irtaza-shahzad/packagescope` |
| GitHub CLI | `gh` 2.105.0, authenticated | `%LOCALAPPDATA%\Programs\gh\bin` (user PATH); use for PRs |
| Path | `D:\Projects\Semester-Work\Semester 7\Information Security\Project` | **Contains spaces** |

## 6. Command cheat sheet (PowerShell)

```powershell
# one-time setup
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"

# quality gates (run before every commit)
ruff check .
ruff format --check .
pytest                       # unit + contract tests (no Docker)
pytest --docker              # also integration + end-to-end tests (Docker Desktop must be running)

# git / PR loop (details: docs/plan/GIT-WORKFLOW.md)
git switch main; git pull --ff-only; git switch -c phase/<n>-<slug>; git push -u origin phase/<n>-<slug>
# ...finish a task -> run checks (Level A, plus B if sandbox/e2e code changed) -> then:
git add -A; git commit -m "feat(scope): what changed [P<n>.<m>]" -m "Checks: A | ruff ok | pytest: N passed"
git push
gh pr create --draft --base main --title "Phase <n>: <name>" --body-file .github/pull_request_template.md   # once per phase
gh pr ready <pr-number>                                                                                    # when the gate passes

# tool (after Phase 1+)
packagescope doctor
packagescope env build
packagescope prep            # needs internet: builds test packages, vendors real tarballs, records npm audit
packagescope scan datefmt-demo@1.1.0
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.1.0
packagescope evaluate --runs 5
```

## 7. Engineering conventions

**Language and dependencies**
- Python `>=3.11`, `src/` layout, package `packagescope`, console script `packagescope`.
- Standard library first. Allowed runtime dependency: `jinja2`. Allowed dev dependencies:
  `pytest`, `pytest-cov`, `ruff`, `jsonschema`. Adding anything else requires an ADR.
- Docker is driven through the `docker` CLI via `subprocess.run([...])` (list form). The Docker
  Python SDK is not used (ADR-0002).
- Container-side code: POSIX `sh` (dash) for `harness.sh`, plain Node.js (no npm deps) for the
  collector and test packages.

**Style**
- `ruff` for lint and format (line length 100). Type hints on all public functions.
  `dataclasses` for models; `to_dict()` / `from_dict()` for JSON round-trips.
- `pathlib.Path` everywhere; never build paths with string concatenation.
- Always open text files with `encoding="utf-8"` and write JSON with `ensure_ascii=False,
  indent=2, sort_keys=True` for stable diffs.
- Never `shell=True`. Never interpolate user input into a shell string.
- Deterministic output: sort lists by a stable key before writing (needed for consistency tests).
- Use `logging` (module-level `logger = logging.getLogger(__name__)`), not `print`, except in the
  CLI presentation layer.
- Console output must be plain ASCII (Windows `cp1252` consoles crash on emoji/box characters).
- Comments explain constraints the code can't show, never narrate the change.

**Tests**
- `tests/unit/` (pure Python, fast, no Docker), `tests/integration/` (Docker), `tests/e2e/`
  (full scenario runs, Docker). Docker tests are skipped unless `pytest --docker` is passed
  (implemented in `tests/conftest.py`).
- Name tests after behaviour (`test_incomplete_run_is_never_reported_clean`). Put the test ID from
  the phase file in the docstring (`"""T-P3-07"""`).
- Fixtures live in `tests/fixtures/` (real strace captures, recorded `npm audit` JSON, sample
  reports). Never hit the network in unit tests.

## 8. Git conventions (full rules: [`docs/plan/GIT-WORKFLOW.md`](docs/plan/GIT-WORKFLOW.md))

- Remote: <https://github.com/irtaza-shahzad/packagescope> (private), default branch `main`.
- **All changes reach `main` through pull requests.** One branch per phase,
  `phase/<n>-<slug>` (e.g. `phase/1-sandbox`), from the latest `main`. Open a **draft PR** after
  the first commit; mark it ready when the phase gate passes. The **owner** reviews and merges
  with **"Create a merge commit"** (no squash, no rebase). Agents do not merge their own PRs.
- **Commit cadence:** after every completed task (`P<n>.<m>`) and at least every 60 minutes of
  work; **push after every commit**.
- **Checks before every commit** (GIT-WORKFLOW §2): Level A always (`ruff check .`,
  `ruff format --check .`, `pytest`); Level B (+ `pytest --docker tests/integration tests/e2e`)
  when sandbox/prep/targets/e2e-covered code changed and before asking for review; Level C (full
  `pytest --docker` + reviewer verification) before the PR is marked ready.
- Commit messages: Conventional Commits + task ID + a `Checks:` line, e.g.
  `feat(sandbox): start per-run collector [P1.6]` / `Checks: A+B | ruff ok | pytest: 31 passed`.
- `wip:` commits are allowed only on phase branches when a session ends with failing tests, and
  must say what fails.
- Never force-push, never amend/rebase pushed commits, never commit to `main` directly.
- Tag milestones on `main` after the owner merges: `v0.1.0` (M1) … `v1.0.0` (final).
- Never commit: `.venv/`, `runs/`, `targets/dist/`, secrets, large binaries other than the
  vendored npm tarballs in `targets/vendor/`.

## 9. End-of-session protocol (mandatory)

Before you stop, in this order:

1. Run the quality gates (section 6) and record the result.
2. Update [`docs/plan/STATUS.md`](docs/plan/STATUS.md): tick completed tasks, set gate status,
   update "Next action", list blockers, add the PR link, bump "Last updated".
3. Append an entry to [`docs/plan/WORKLOG.md`](docs/plan/WORKLOG.md) using its template: what
   changed, files touched, commits made, tests run with pass/fail counts, decisions, open issues,
   next step.
4. Add user-visible changes to `CHANGELOG.md` under `[Unreleased]`.
5. Commit on the phase branch (Conventional Commit + `Checks:` line; `wip:` if tests fail) and
   **push**. Make sure the phase's draft PR exists and its checklist reflects the current state.
   Nothing may be left uncommitted or unpushed at the end of a session.

## 10. When you are blocked

- Write the blocker in `STATUS.md` → "Blockers" with what you tried and the evidence (error text).
- Check [`docs/plan/RISKS.md`](docs/plan/RISKS.md); many expected problems already have a
  documented mitigation (e.g. strace permissions in Docker Desktop, CRLF line endings, npm trying
  the network).
- Propose options to the owner. Do **not** silently drop a requirement or fake a result.
- If behind schedule, follow the cut list in [`docs/plan/ROADMAP.md`](docs/plan/ROADMAP.md) §5
  in order, and record each cut in `STATUS.md` and `SCOPE.md`.

## 11. Windows and Docker gotchas (read once)

- **CRLF:** shell scripts copied into Linux containers must use LF. `.gitattributes` enforces this;
  the Dockerfile also strips `\r` defensively. If you see `/bin/sh^M: bad interpreter` or
  `set: Illegal option -`, it's CRLF.
- **Paths with spaces:** pass every path as its own list element to `subprocess`; bind mounts look
  like `["-v", f"{host_path}:/input:ro"]` with `host_path` absolute (`Path.resolve()`).
- **PowerShell 5.1:** no `&&`/`||`; `$LASTEXITCODE` holds the last native exit code.
- **Docker Desktop must be running.** `packagescope doctor` must give a clear message if it isn't.
- **Encoding:** set `PYTHONUTF8=1` if needed; prefer ASCII console output anyway.
- **Bind-mount performance** on Windows is slow; keep raw trace files reasonably sized
  (`strace -s 256`, selected syscalls only).

## 12. Global definition of done

A task is done when: the code matches the spec (or the spec was updated), tests exist and pass,
`ruff` is clean, no safety rule is violated, docs that describe the behaviour are accurate,
`STATUS.md`/`WORKLOG.md` are updated, the work is committed (after its checks) and pushed to the
phase branch with an open PR, and the owner can verify it using the "Reviewer verification" steps
in the phase file. A phase is **done** only when its PR is merged into `main` by the owner.

## 13. Documentation map

See [`docs/README.md`](docs/README.md) for the full index and recommended reading order.
