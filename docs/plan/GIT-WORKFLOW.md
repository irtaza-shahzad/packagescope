# Git and Pull-Request Workflow

Binding for every agent and for the owner. Goals: `main` is always green and demo-able, every
change arrives through a reviewed pull request, history is never rewritten, and we can return to
the state after any completed task at any time.

Repository: <https://github.com/irtaza-shahzad/packagescope> (private). Default branch: `main`.

---

## 1. Branch model

| Branch | Purpose | Created from | Merged into |
|---|---|---|---|
| `main` | Always passing, always runnable. Only changes via merged PRs | — | — |
| `phase/<n>-<slug>` | All work for one phase (e.g. `phase/1-sandbox`) | latest `main` | `main` via PR |
| `phase/<n><letter>-<slug>` | A split part of a phase worked in parallel (e.g. `phase/5a-advisory-summary`) | latest `main` | `main` via PR |
| `fix/<slug>` | Bug fix or revert after a phase was merged | latest `main` | `main` via PR |
| `docs/<slug>` | Documentation-only changes outside a phase | latest `main` | `main` via PR |

Branch names for each phase are fixed in the phase files.

## 2. Commit cadence (the rule)

**Commit after every completed task** (each `P<n>.<m>` checklist item in the phase file) **and at
least every 60 minutes of active work**, whichever comes first. **Push after every commit** so
GitHub is always the backup.

Before **every** commit, run the checks for its level and only commit if they pass:

| Level | When | Commands (PowerShell) | Must be |
|---|---|---|---|
| **A** | Every commit | `ruff check .` ; `ruff format --check .` ; `pytest` | All pass |
| **B** | Commits that touch `sandbox/`, `src/packagescope/sandbox/`, `src/packagescope/prep/`, `targets/`, or anything an integration/e2e test covers — and **always before the first push of the day and before asking for review** | Level A + `pytest --docker tests/integration tests/e2e` (Docker Desktop running) | All pass (tests for later phases that don't exist yet are fine) |
| **C** | Before marking the PR "Ready for review" and before merge | `pytest --docker` (full suite) + the phase file's "Reviewer verification" commands | All pass; outputs pasted into the PR |

Every commit message records what was checked (see §3). Never write "checks passed" without
having run them in that state of the code.

**WIP exception:** if a session must end while tests fail (interruption, blocker), commit on the
phase branch with type `wip` and say exactly what fails. A `wip:` commit is never the head of a PR
that is marked ready, and is never allowed on `main` as the last commit of a merge.

## 3. Commit messages

[Conventional Commits](https://www.conventionalcommits.org/) + the task ID + a `Checks:` trailer:

```
feat(sandbox): start per-run collector and wait for READY [P1.6]

Collector runs on packagescope-net with alias "collector"; runner polls
docker logs for READY (max 10 s) before starting the sandbox.

Checks: A+B | ruff ok | pytest: 31 passed, 9 skipped | pytest --docker tests/integration tests/e2e: 9 passed
```

Types: `feat`, `fix`, `test`, `docs`, `refactor`, `chore`, `ci`, `wip`. Scopes: `cli`, `sandbox`,
`prep`, `trace`, `rules`, `compare`, `advisory`, `report`, `eval`, `targets`, `plan`, `docs`.
One logical change per commit; keep code, its tests and the spec update in the same commit.

## 4. Pull-request process

1. **Start the phase**
   ```powershell
   git switch main
   git pull --ff-only
   git switch -c phase/1-sandbox
   git push -u origin phase/1-sandbox
   ```
2. **Open a draft PR after the first commit** (so progress is visible on GitHub):
   ```powershell
   gh pr create --draft --base main --head phase/1-sandbox `
     --title "Phase 1: Sandbox environment and first detection" `
     --body-file .github/pull_request_template.md
   ```
3. **Work in task-sized commits** (§2), pushing each one. Tick the PR checklist as you go
   (`gh pr edit <n> --body-file <file>` or the web UI).
4. **Gate:** when the phase exit gate passes, run Level C, paste the outputs into the PR body,
   then `gh pr ready <n>`. Set the phase state in `STATUS.md` to `Gate review` and put the PR link
   there.
5. **Owner review and merge:** the owner runs the phase's "Reviewer verification" and merges with
   **"Create a merge commit"** (`gh pr merge <n> --merge --delete-branch`). **No squash, no
   rebase merges** — they would erase the task-level commits we want to be able to return to.
   Agents never merge their own PR unless the owner explicitly says so in chat.
6. **Tag the milestone** (if the phase ends one), on `main` after the merge:
   ```powershell
   git switch main
   git pull --ff-only
   git tag -a v0.1.0 -m "M1: First detection"
   git push origin v0.1.0
   ```
7. **Next phase** branches from the updated `main`. Record the merge in `STATUS.md`
   (Owner approved ☑, PR link, tag).

Parallel branches (e.g. `phase/5a-...`): bring in new `main` changes with `git merge main`
(never rebase a pushed branch).

## 5. Hard rules

- Never commit directly to `main`. (The single exception was the initial planning commit that
  created the repository.)
- Never `git push --force` / `--force-with-lease`, never amend or rebase commits that were pushed.
- Never merge a PR whose head is red (failing checks or `wip:` head).
- Never commit `.venv/`, `runs/`, `targets/dist/`, secrets or real credentials (see `.gitignore`).
- Every merged PR leaves `STATUS.md`, `WORKLOG.md` and `CHANGELOG.md` updated.

## 6. Going back in time

| Need | Command |
|---|---|
| See history with merges and tags | `git log --oneline --graph --decorate --all` |
| Inspect the code at a milestone or task commit (read-only) | `git switch --detach v0.1.0` (or a commit hash) ... then `git switch main` |
| Restore one file from an older commit | `git restore --source <commit> -- <path>` (then commit via a `fix/` PR) |
| Undo a whole merged phase | `git switch -c fix/revert-phase-4 main` ; `git revert -m 1 <merge-commit>` ; PR |
| Undo one bad commit | `git revert <commit>` on a `fix/` branch ; PR |
| Start over from a milestone on a new branch | `git switch -c fix/from-v0.2.0 v0.2.0` |

Milestone tags (ROADMAP §4): `v0.1.0` M1, `v0.2.0` M2, `v0.3.0` M3, `v0.9.0` M4, `v1.0.0` M5.

## 7. Tooling

- `git` 2.43 with Git Credential Manager (HTTPS auth already configured for `irtaza-shahzad`).
- GitHub CLI `gh` v2.105.0 (portable install at `%LOCALAPPDATA%\Programs\gh\bin`, on the user
  PATH; authenticated as `irtaza-shahzad`, scopes include `repo` and `workflow`) is used for PRs
  (`gh pr create/ready/view/checks/merge`). If a terminal doesn't find `gh`, open a new terminal
  or call `& "$env:LOCALAPPDATA\Programs\gh\bin\gh.exe"`. Web UI fallback:
  <https://github.com/irtaza-shahzad/packagescope/pulls>.
- **Windows PowerShell 5.1 quirk:** never pass PR/commit text containing double quotes as a
  command-line argument (`gh pr create --body "..."` gets split into "unknown arguments"). Write
  the text to a file and use `--body-file <file>` / `git commit -F <file>`.
- Repository settings enforce the merge method: **squash and rebase merging are disabled**, only
  merge commits are allowed; merged branches are deleted automatically (their commits stay in
  `main`'s history).
- Branch protection rules are not available for private repos on the free plan, so the other
  rules in §5 are enforced by convention and review.
