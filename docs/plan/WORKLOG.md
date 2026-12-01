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

### 2026-11-25 09:50 (UTC+5) — Planning — planning agent

**Goal of session:** Define the commit/PR workflow and create the GitHub repository.

**Done:**
- Added `docs/plan/GIT-WORKFLOW.md`: branch model, commit after every task (and at least hourly), check levels A/B/C before commits, `Checks:` line in commit messages, draft-PR-per-phase process, owner merges with merge commits only, no force-push/rewrites, how to go back to any task or milestone.
- Wired the workflow into `AGENTS.md` (rule 10, cheat sheet, §8, §9, definition of done), every phase file's exit gate ("Delivery"), the PR template, `ROADMAP.md` §6, `TEST-STRATEGY.md` §3.1, docs index.
- `git init -b main` in `Project/`; initial commit `5b7e934` (the only direct commit to `main`).
- Created private repo <https://github.com/irtaza-shahzad/packagescope> via the GitHub API (squash/rebase merges disabled, merge commits only, delete branch on merge); pushed `main`.
- Installed GitHub CLI 2.105.0 (portable) to `%LOCALAPPDATA%\Programs\gh\bin`, added to user PATH, authenticated as `irtaza-shahzad`.
- This update is delivered as PR from `docs/repo-setup`.

**Files changed:** `docs/plan/STATUS.md`, `docs/plan/GIT-WORKFLOW.md`, `docs/plan/RISKS.md`, `docs/plan/WORKLOG.md`, `AGENTS.md`, `CHANGELOG.md`.

**Tests / checks run:** n/a (documentation only); markdown link check passed.

**Decisions / spec changes:** STATUS D1 and D2 decided.

**Open issues / risks:** R-17 — the parent "Information Security" repo still tracks some old `Project/` files; owner to add `Project/` to its `.gitignore` and untrack.

**Next step:** Owner merges PR `docs/repo-setup`; agent starts Phase 0 on `phase/0-bootstrap`.

### 2026-11-25 10:00 (UTC+5) — Planning — planning agent

**Goal of session:** Apply owner decisions and tidy repositories (owner asked the agent to merge).

**Done:**
- Merged PR #1 (merge commit `0ffffdf`) on the owner's instruction.
- Parent "Information Security" repo: added `/Project/` to `.gitignore`, untracked old `Project/` files, committed `1b29d99` and pushed. Other uncommitted work in the parent repo was left untouched.
- Recorded owner decisions: D3 no license file; D4 no AI-assistance disclosure section; D5 `seccomp=unconfined` accepted as last-resort strace fallback for the sandbox container only. Updated STATUS, SANDBOX-SPEC §3, PHASE-1 gate, PHASE-8 P8.8, ROADMAP, RISKS (R-01, R-17), REPOSITORY-LAYOUT, SUBMISSION-CHECKLIST, SECURITY-ANALYSIS, VIVA-QA, PRD.

**Files changed:** see commit on `docs/owner-decisions`.

**Tests / checks run:** markdown link check.

**Next step:** Phase 0 on `phase/0-bootstrap`.

### 2026-11-25 10:10 (UTC+5) — Phase 0 — Phase 0 agent

**Goal of session:** Complete Phase 0 (bootstrap and tooling) and bring it to gate review.

**Done:**
- P0.1–P0.7 committed one task per commit on `phase/0-bootstrap` (`838cd98`, `a4dff4b`, `58f9a79`, `cc5d2eb`, `53a27cc`, `a9ef982`, plus this docs commit); draft [PR #3](https://github.com/irtaza-shahzad/packagescope/pull/3) opened after P0.1.
- CLI skeleton declares every subcommand and option from CLI-SPEC; stubs print `<command>: not implemented yet (planned in Phase N)` and exit 4. argparse errors are caught in `main()` and returned as exit 2 (no `SystemExit` escapes).
- `config.py` now holds the shared constants (image, network, container prefix, default timeouts, watchdog margin, default formats/phases) used as CLI defaults.

**Files changed:** `pyproject.toml`, `src/packagescope/**`, `tests/**`, `targets/{vendor,advisories}/.gitkeep`, `evaluation/results/final/.gitkeep`, `.github/workflows/ci.yml`, `scripts/setup.ps1`, `README.md`, `CHANGELOG.md`, `docs/plan/STATUS.md`, `docs/plan/WORKLOG.md`.

**Tests / checks run (paste summary lines):**
- `pytest -q` -> `28 passed` (T-P0-01..05 plus usage-error, ASCII-output and `python -m` checks)
- `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `already formatted`
- GitHub Actions `ci` on Python 3.11 and 3.13 -> success (push and pull_request runs)
- `scripts/setup.ps1` in Windows PowerShell 5.1 on a fresh clone: venv created, install OK, `packagescope --version` -> `packagescope 0.1.0.dev0`, `scan x@1.0.0` -> Phase 3 message, exit 4, `pytest` 28 passed; re-run on existing venv OK
- T-P0-05 sanity: a planted CRLF file under `sandbox/` made the test fail as intended (file removed)

**Decisions / spec changes (small, within spec):**
- `pyproject.toml` adds `addopts = "-p pytester"` (needed by T-P0-04) and `authors`.
- `tests/`, `tests/unit/`, `tests/integration/`, `tests/e2e/` are packages (`__init__.py`) so test files with the same basename in different folders do not collide.
- `prep` also declares `--refresh-advisories` (named in CLI-SPEC prose); `report --format` defaults to `md,html` (CLI-SPEC gives no default).
- Stub phase mapping: doctor/env/prep -> 1, list/scan -> 3, compare -> 4, advisory -> 5, report -> 6, evaluate -> 7. Phase 1 replaces the `scan` stub with an install-only scan.

**Open issues / risks:** none new. Files written on Windows have CRLF in the working copy until git renormalises them; T-P0-05 will catch this for `sandbox/` in Phase 1.

**Next step:** Owner verifies and merges PR #3; agent starts Phase 1 on `phase/1-sandbox`.

### 2026-11-25 10:50 (UTC+5) — Phase 1 — Phase 1 agent

**Goal of session:** Merge Phase 0 (owner instruction in chat) and complete Phase 1 to gate review.

**Done:**
- Merged PR #3 (merge commit `cbab1d2`) on the owner's instruction; branched `phase/1-sandbox`; draft [PR #4](https://github.com/irtaza-shahzad/packagescope/pull/4).
- Started Docker Desktop (was not running).
- P1.1 image (`node:22-bookworm-slim` + strace), harness (install + use phases, per-phase exit files, `use_skipped_*` markers), collector (64 KiB body cap, SIGTERM handler).
- P1.2 `DockerClient` (list args, timeouts, daemon-down -> `DockerUnavailableError` with remediation text).
- P1.3 `env build|up|down|status`, `doctor` (docker, image, network internal, strace probe with the real hardening flags, tarball hashes, advisories, Python, jinja2).
- P1.4 `datefmt-demo` 1.0.0 / 1.1.0 (payload exactly as TARGET-PACKAGES §1.3), catalog, usage script.
- P1.5 deterministic `tarfile` builder (CRLF normalised to LF for text files so hashes do not depend on checkout settings), catalog loader + spec validation, lock file rewritten only when hashes change, `prep --targets-only`.
- P1.6 runner + `scan` (run dir, canary, collector READY wait, watchdog, cleanup in `finally`, `manifest.json`, `sandbox.log`).
- P1.7 first-detection helper + integration/e2e tests; P1.8 fixtures; P1.9 ADR-0001 log.

**Commits:** `ebd5daf` P1.1, `56ee763` P1.2, `0ded82a` P1.4, `06442c9` P1.5, `8049eba` P1.3, `aeacedc` P1.6, `b49709f` P1.7, `b46bd34` + `a8783cb` P1.8, `1744bd8` P1.9, plus this docs commit.

**Files changed:** `sandbox/image/*`, `src/packagescope/{config,catalog,cli}.py`, `src/packagescope/sandbox/{docker,runner,doctor}.py`, `src/packagescope/prep/build_targets.py`, `targets/**`, `tests/**`, `.gitattributes`, docs listed under decisions.

**Tests / checks run (paste summary lines):**
- `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `96 files already formatted`
- `pytest -q` -> `87 passed, 16 skipped`
- `pytest --docker -q` -> `102 passed, 1 skipped in 97.76s` (skip = no npm command builders yet, Phase 5)
- Reviewer verification (agent run): `doctor` exit 0 (2 WARN: no real packages / advisories yet); `prep --targets-only` twice -> same SHA-256, lock unchanged; `scan 1.0.0` -> 0 credential matches, 0 collector requests; `scan 1.1.0` -> 1 credential match, 1 collector request; no `packagescope-*` containers left
- CI green on Python 3.11 and 3.13, including `test_committed_lock_matches_sources` (tarball hashes identical on Linux CI and Windows)

**Decisions / spec changes:**
- **Canary on stdin, not `-e`:** an env var stays readable in `/proc/1/environ` of the `--init` process even after the harness unsets it, so a package could learn the canary without opening the credential files. Now `docker run -i` + first stdin line; T-P1-09 asserts the canary is absent from every readable `/proc/<pid>/environ`. Updated SANDBOX-SPEC §3/§4, SAFETY-POLICY, REQUIREMENTS FR-SBX-05, ARCHITECTURE.
- **strace `--seccomp-bpf` + trace written in the container then copied to `/out`:** same events, install 17.6 s -> 6-9 s end to end (bench: 11.9 s -> 2.9 s). Measurements in the ADR-0001 amendment; SANDBOX-SPEC §4/§5 updated; THREAT-MODEL T5 mentions the trace directory.
- **No strace fallback needed** (D5 fallback unused): works with `--cap-drop ALL` + `no-new-privileges` + default seccomp.
- Manifest gains `network.collector_ready`, `sandbox_exit_code`, `sandbox_s`; `usage_script`/`policy` may be `null` (DATA-CONTRACTS §2).
- `scan` exits 3 and prints `INCONCLUSIVE` until Phases 2-3 add analysis (never a clean exit 0 without analysis).
- Run files (`manifest.json`, `sandbox.log`) written with LF; `.gitattributes` gains `*.log text eol=lf`.
- Fixtures: `tests/fixtures/traces/datefmt-demo-{1.0.0,1.1.0}.{install,use}.trace` (437 KB / 452 KB / 4.8 KB / 4.8 KB), matching `.manifest.json` and `.phases.log`, `tests/fixtures/collector/datefmt-demo-1.1.0.collector.jsonl`.

**Open issues / risks:** R-01 closed, R-02 verified for install (re-check use phase in Phase 3), R-05 and R-12 mitigated. Trace tampering by same-UID package code remains a documented limitation (THREAT-MODEL T5). The sandbox image on this machine was built from the final harness (`sha256:1c8f43a0befa`); rebuild with `packagescope env build` after any change under `sandbox/image/`.

**Next step:** Owner verifies and merges PR #4, tags `v0.1.0`; agent starts Phase 2 (trace parser) using the committed fixtures.

### 2026-11-25 11:30 (UTC+5) — Phase 2 — Phase 2 agent

**Goal of session:** Merge Phase 1 (owner instruction in chat), tag M1, complete Phase 2 to gate review.

**Done:**
- Merged PR #4 (merge commit `daf166e`), tagged `v0.1.0` (M1 First detection), branched `phase/2-trace-parser`, draft [PR #5](https://github.com/irtaza-shahzad/packagescope/pull/5).
- P2.1 models; P2.2/P2.3 parser and decoders; P2.4 process tree; P2.5 event builder; P2.6 normalizer, default policy file and loader; P2.7 observed actions; P2.8 runner/CLI hook; P2.9 docs.

**Commits:** `211a2a2` P2.1-P2.3, `6f12e67` + `74d73d9` P2.4 (the second commit fixes formatting that slipped past a non-gating check script; checks are now run by a gating script that stops on any non-zero exit), `7a9a8fb` P2.5/P2.6, `9122158` P2.7, `f1e4f04` + `a789731` P2.8, plus this docs commit.

**Files changed:** `src/packagescope/models.py`, `src/packagescope/trace/{parser,process_tree,events,normalize}.py`, `src/packagescope/analysis/{policy,observed}.py`, `src/packagescope/policy/default_policy.toml`, `src/packagescope/sandbox/runner.py`, `src/packagescope/cli.py`, `pyproject.toml`, `tests/unit/test_{parser,parser_perf,process_tree,events,normalize,policy,observed,real_fixtures,scan_pipeline}.py`, `tests/e2e/test_first_detection.py`, docs listed under decisions.

**Tests / checks run (paste summary lines):**
- `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `111 files already formatted`
- `pytest -q` -> `150 passed, 17 skipped`
- `pytest --docker tests/integration tests/e2e -q` -> `16 passed in 127.63s` (includes the new `events.jsonl` e2e assertion)
- Coverage (`pytest tests/unit --cov=packagescope.trace --cov=packagescope.analysis`): parser 91 %, process_tree 96 %, events 99 %, normalize 100 %, policy 100 %, observed 100 %; total 95 % (target for `packagescope.trace` >= 85 %)
- T-P2-11: 20 000 synthetic lines parse in 1.05 s (limit 3 s)
- Parse stats, committed fixtures (lines / parsed / ignored / unparsed): 1.0.0 install 1992 / 1980 / 12 / 0; 1.0.0 use 33 / 26 / 7 / 0; 1.1.0 install 2090 / 2062 / 28 / 0; 1.1.0 use 33 / 26 / 7 / 0
- Real scans today: `scan datefmt-demo@1.0.0` -> install file 1954, network 0, process 3 (1990 lines, 0 unparsed); `scan datefmt-demo@1.1.0` -> install file 1999, network 3, process 15 (2086 lines, 0 unparsed), exit 3 (INCONCLUSIVE until Phase 3). `Select-String ... aws/credentials` on the 1.1.0 `events.jsonl` -> 1 event, `node lib/setup.js`, tgid 32, evidence `raw/install.trace` line 1478
- FR-MON-05 check: observed-action signatures of today's runs equal those of the Phase 1 fixture runs (1.0.0: 5/5, 1.1.0: 11/11), despite different run ids

**Decisions / spec changes:**
- **Relative paths use the `-yy` dirfd annotation.** strace prints the cwd as `AT_FDCWD</sandbox/project/node_modules/datefmt-demo>`, which is exact (lifecycle scripts run in the package directory, not `/sandbox/project`). Without an annotation the path stays as-is. Both mark `details.relative=true` and add `requested`/`cwd`. Phase file P2.4 and DATA-CONTRACTS §3 updated.
- **Event `process` = program before the call**, so `exec /usr/bin/uname` is attributed to `node lib/setup.js` (the launcher), matching the PS-R3 example in CLI-SPEC. Documented in DATA-CONTRACTS §3.
- **Network outcome `sent`** for a successful `sendto`/`sendmsg` with an address (contract only had `connected`); DATA-CONTRACTS §3 and DETECTION-RULES PS-R2 updated. Sends with a `NULL` address are not events (their `connect` is).
- **Unreturned calls** (process killed mid-call, or trace ends) become records with `retval: null`, `success: false`; they are not counted as unparsed.
- **Spawn links collected up front:** a `vfork` split into unfinished/resumed reveals the child pid only after the child's `execve`; records are ordered by start line and child->parent links are pre-computed, so the child still inherits the parent's program.
- **Policy file and loader added in Phase 2** (`default_policy.toml` verbatim from DETECTION-RULES §2; `analysis/policy.py`) because endpoint labels and the noise filter are needed now. The manifest's `policy` field is filled from Phase 2 (DATA-CONTRACTS §2). `--policy` is wired; a broken policy file exits 4 before any container starts.
- **`parse_stats.json`** written next to `events.jsonl` (new DATA-CONTRACTS §3a; ARCHITECTURE run-dir listing updated).
- Ruff: `S108` ignored under `tests/` only (trace data contains container `/tmp/...` paths).

**Open issues / risks:**
- Noise calibration candidates for Phase 3: `/etc/netsvc.conf` and `/etc/svc.conf` (failed opens by node's resolver during npm's own work, present in the benign baseline) are currently "notable" observed actions. Not added to the noise list yet: calibration and its justification belong to Phase 3 (DETECTION-RULES §8).
- The trace root shows `exe: null` / `pid 19` for its single pre-exec event (the `execve` of npm itself).

**Next step:** Owner verifies and merges PR #5; agent starts Phase 3 (rules, verdict, use phase) on `phase/3-rules-verdict`.

### 2026-11-25 13:10 (UTC+5) — Phase 3 — Phase 3 agent

**Goal of session:** Merge Phase 2 (owner instruction in chat) and complete Phase 3 to gate review.

**Done:**
- Merged PR #5 (merge commit `cb0d843`); no tag for Phase 2 (M2 is tagged at the end of Phase 3). Branched `phase/3-rules` (the phase file's name; STATUS previously said `phase/3-rules-verdict`), draft [PR #6](https://github.com/irtaza-shahzad/packagescope/pull/6).
- P3.1 use phase verified (harness/runner support existed since Phase 1); P3.2 `datefmt-demo` 1.2.0 / 1.3.0 and `failure-crash.js`; P3.3 watchdog + cleanup tests; P3.5 delivery analysis; P3.6 rules PS-R1..R5; P3.7 verdict; P3.8 `report.json`; P3.9 CLI summary, `--runs` consistency, `-q`, `list`; P3.10 calibration; P3.11 fixtures; P3.12 docs.

**Commits:** `298ca93` P3.2, `a9fabfc` P3.1 (CR fix), `c948d35` P3.5/P3.6, `b352791` P3.7, `844bf2a` P3.8/P3.9, `0019cee` P3.10, `44fdb64` P3.3/P3.11, plus this docs commit.

**Files changed:** `sandbox/image/{harness.sh,collector.js}`, `src/packagescope/models.py`, `src/packagescope/analysis/{delivery,rules,verdict,assess}.py`, `src/packagescope/report/{builder,console}.py`, `src/packagescope/sandbox/runner.py`, `src/packagescope/cli.py`, `src/packagescope/policy/default_policy.toml`, `targets/controlled/datefmt-demo/{1.2.0,1.3.0}/`, `targets/usage/failure-crash.js`, `targets/catalog{,.lock}.json`, `tests/fake_docker.py`, `tests/unit/test_{rules,delivery,verdict,manifest,runner_watchdog,cli_output,cli_list,scenario_fixtures,targets,scan_pipeline,catalog,policy}.py`, `tests/integration/{test_canary,test_cleanup}.py`, `tests/e2e/test_scenarios.py`, `tests/fixtures/{traces,collector,reports}/`, docs listed under decisions.

**Tests / checks run (paste summary lines):**
- `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `130 files already formatted`
- `pytest -q` -> `213 passed, 24 skipped`
- `pytest --docker -q` (Level C) -> `236 passed, 1 skipped in 219.45s`
- Real scans on the rebuilt image (collector creates an empty log):
  - S1 `scan datefmt-demo@1.0.0` -> `NO_VIOLATIONS_OBSERVED (test complete)`, 0 findings, exit 0
  - S2 `scan datefmt-demo@1.1.0` -> `REVIEW_REQUIRED`, 7 findings (3 high, 4 medium), install: 7, use: 0, exit 1
  - S3 `scan datefmt-demo@1.2.0` -> `REVIEW_REQUIRED`, 7 findings, install: 0, use: 7, exit 1
  - S4 `scan datefmt-demo@1.3.0 --use-timeout 10` -> `INCONCLUSIVE`, reason `use_timed_out`, exit 3
  - S4b `scan datefmt-demo@1.0.0 --usage targets/usage/failure-crash.js` -> `INCONCLUSIVE`, reason `use_failed`, exit 3
  - `scan "../evil@1.0.0"` -> `error: invalid package spec ...`, exit 2
  - `scan datefmt-demo@1.1.0 --runs 3` -> `Consistency:  consistent across 3 runs (REVIEW_REQUIRED x3; identical findings)`, exit 1
- Calibration (DETECTION-RULES §8): `scan datefmt-demo@1.0.0 --runs 3` -> 0 findings in each run, `consistent across 3 runs (NO_VIOLATIONS_OBSERVED x3; identical findings)`; one more single run also had 0 findings (4/4). lodash is not vendored yet (Phase 5), so its calibration happens there.

**Decisions / spec changes:**
- **Noise additions** (justification required by DETECTION-RULES §8): `/etc/svc.conf` and `/etc/netsvc.conf`. They are failed opens by Node's DNS resolver (c-ares), which probes these resolver-order files exactly like the already-listed `/etc/host.conf` and `/etc/nsswitch.conf`. They are present in every benign baseline run, contain no secrets, and are not under any sensitive pattern. Only observed-action notability changes; no finding was suppressed, and the events stay in `events.jsonl`.
- **Collector creates an empty log at startup.** Before, a run where nothing contacted the collector had no log file, which is indistinguishable from a broken collector and would have made every benign run `INCONCLUSIVE (collector_unavailable)`. SANDBOX-SPEC §6 and DETECTION-RULES §5 updated.
- **CR stripped from the stdin canary** in `harness.sh`. On Windows, text-mode stdin turns `\n` into `\r\n`, so the fake credential files carried `canary\r`. Delivery detection was unaffected (substring match), but the files differed from the spec. SANDBOX-SPEC step 2 updated; integration test asserts no `\r`.
- **New reason codes** `install_not_run`, `use_not_run` and `use_not_run_no_usage_script`. Trace problems carry two codes (`<phase>_error` plus `trace_missing:` / `trace_unparseable:`). DETECTION-RULES §5 updated.
- **`report.json` additions**: `incompleteness_texts` and `network.collector_available`. The advisory placeholder uses `not_published` for `registry: false` packages (an existing §6 code). DATA-CONTRACTS §5 also gained the `extra` contents for PS-R1, PS-R3 and PS-R5, and the evidence `outcome` values.
- **Console summary** adds `Reason:` / `Note:`, `Phases:` and `Traces:` lines. `Report:` points at `report.json` until Phase 6. `-q` is the global option (`packagescope -q scan ...`). The `--runs` exit code is 1 if any run is REVIEW_REQUIRED, else 3 if any run is non-zero. CLI-SPEC updated.
- CLI-SPEC / DATA-CONTRACTS / SANDBOX-SPEC edits for P3.8/P3.9 landed in the docs commit rather than in the code commits; the code commits were self-consistent and the specs were updated before the PR was marked ready.

**Open issues / risks:**
- Scan wall time is about 12-25 s, of which the sandbox is 8-18 s. The rest is collector start/stop and container removal on Docker Desktop. This is acceptable for now (NFR-PERF-01: < 60 s) and is a candidate to measure in Phase 7.
- The PS-R5 chain fires on both payload versions (optional ground truth), so S2/S3 have 7 findings rather than the 6 required ones.
- The owner's machine needs `packagescope env build` once, because `collector.js` changed. Without the rebuild, benign runs report `collector_unavailable`.

**Next step:** Owner rebuilds the image, verifies and merges PR #6, tags `v0.2.0`; agent starts Phase 4 (compare) on `phase/4-compare`.

### 2026-11-25 23:55 (UTC+5) — Phase 4 — Phase 4 agent

**Goal of session:** Merge Phase 3 (owner instruction) and build version comparison (Phase 4) up to its gate.

**Done:**
- Merged [PR #6](https://github.com/irtaza-shahzad/packagescope/pull/6) (`fad8c46`, merge commit) and tagged `v0.2.0` (M2). Branched `phase/4-compare`; draft [PR #7](https://github.com/irtaza-shahzad/packagescope/pull/7).
- P4.1-P4.7: `analysis/compare.py`. It loads two run directories, diffs observed-action signatures by phase set, builds the findings delta, the verdict change, the advisory delta, status/reasons and the headline, and diffs lifecycle scripts from the tarballs. The CLI `compare` runs fresh scans or reuses `--old-run/--new-run`; console summary and `-q` line in `report/console.py`.
- P4.8: comparison fixtures C1, C2, C3 and self-compare. The S1-S4b `report.json` fixtures were refreshed with the calibrated policy, so C1 can be reproduced from the S1/S2 fixtures (unit test).
- Level C investigation. The first full `pytest --docker` failed `test_c2`/`test_c3` (`network:connect:collector:8080` missing from `added`/`phase_changed`). In the failing 1.2.0 run, `collector` resolved to two addresses (172.22.0.2, this run's collector, and 172.22.0.4). The payload posted to .4, so this run's collector log stayed empty, no PS-R4 fired, and the target was not normalized. Root cause: two `pytest --docker` sessions were running at the same time (`pytest-69`, 18:15-18:21 UTC, and `pytest-70`, 18:18-18:25 UTC), and both put a container with alias `collector` on `packagescope-net`. A stale-DNS hypothesis was tested (4 remove/recreate rounds) and ruled out. The findings themselves were still reported (REVIEW_REQUIRED), so this was lost evidence, not a false clean.
- Fix: `runner.check_network_free` refuses a scan (exit 4, before the run directory is created) while any other container is attached to `packagescope-net`, and re-checks right after its own collector starts; on that failure it removes the collector and never runs the sandbox. Verified against real Docker: a dummy container with alias `collector` on the network makes `scan` exit 4 with the message and leaves no containers.

**Commits:** `6c6698a` P4.1-P4.7, `0e31ef9` P4.5 e2e, `b80a6a8` P4.8, `586afd7` network guard, plus this docs commit.

**Files changed:** `src/packagescope/analysis/compare.py`, `src/packagescope/cli.py`, `src/packagescope/report/console.py`, `src/packagescope/sandbox/{docker,runner}.py`, `tests/fake_docker.py`, `tests/unit/test_{compare,compare_cli,comparison_fixtures,lifecycle_diff,network_guard}.py`, `tests/e2e/test_comparisons.py`, `tests/fixtures/reports/` (C1, C2, C3, self; S1-S4b refreshed), `docs/architecture/{CLI-SPEC,DATA-CONTRACTS,SANDBOX-SPEC}.md`, `docs/plan/{RISKS,STATUS,WORKLOG}.md`, `docs/plan/phases/PHASE-4-compare.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):**
- `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `137 files already formatted`
- `pytest -q` -> `244 passed, 28 skipped`
- `pytest --docker -q` (Level C, single session) -> `271 passed, 1 skipped in 433.55s` (skip = npm builder placeholder for Phase 5)
- Reviewer verification on real scans:
  - `compare datefmt-demo@1.0.0 datefmt-demo@1.1.0` -> "1.1.0 introduces 6 new install-time actions, including 3 high-severity findings.", verdict NO_VIOLATIONS_OBSERVED -> REVIEW_REQUIRED, Lifecycle `+postinstall`, exit 1
  - `compare datefmt-demo@1.0.0 datefmt-demo@1.2.0` -> "1.2.0 introduces 5 new use-time actions, including 3 high-severity findings; installation behaviour is unchanged.", new findings install: 0, use: 7, exit 1
  - `compare datefmt-demo@1.1.0 datefmt-demo@1.2.0` -> "5 actions moved from installation to use; 1 action no longer observed.", Lifecycle `-postinstall`, exit 1
  - `compare datefmt-demo@1.0.0 datefmt-demo@1.0.0` -> "No differences in observed actions.", exit 0
  - `-q compare datefmt-demo@1.0.0 datefmt-demo@1.3.0 --old-run <1.0.0 run> --new-run <S4 run>` -> `INCONCLUSIVE datefmt-demo 1.0.0 -> 1.3.0 added=0 phase_changed=0 removed=0 new_findings=0 ...`, exit 3

**Decisions / spec changes:**
- DATA-CONTRACTS §8: `policy_sha256` on each side and `warnings: ["policy_mismatch"]` when they differ; `findings_delta.not_observed_incomplete` (old-only findings when the new run is incomplete, so they are never called "resolved"); reasons prefixed `old:`/`new:`; exit code precedence (1 if new findings or new verdict REVIEW_REQUIRED, else 3 if inconclusive, else 0); headline grammar; lifecycle definition.
- CLI-SPEC `compare`: console format, `-q` line, run-directory validation (must hold the named version), `--runs` other than 1 rejected (exit 2).
- SANDBOX-SPEC §7 steps 4-5 and RISKS R-19: scans run one at a time; the runner enforces it.
- The phase file's example headlines said 6 use-time actions / 6 moved actions. As built, C2 has 5 and C3 has 5 moved plus 1 removed: the sixth C1 action is the `/usr/bin/sh` postinstall runner, which exists only at install time. The ground-truth signatures are all covered; the phase file notes the as-built text.

**Open issues / risks:**
- Concurrent scans are refused rather than supported. A per-run network would allow parallelism but needs an ADR; not needed for the evaluation (Phase 7 runs sequentially).
- Phase 4 changed no sandbox image files, so no `env build` is needed.

**Next step:** Owner verifies and merges PR #7; agent starts Phase 5 (advisories + real packages) on `phase/5-advisories`.

### 2026-11-26 00:54 (UTC+5) — Phase 5 — Phase 5 agent

**Goal of session:** Merge approved Phase 4 and complete Phase 5 advisory integration and real-package scans to gate review.

**Done:**
- Merged [PR #7](https://github.com/irtaza-shahzad/packagescope/pull/7) as merge commit `5352dc8` on the owner's instruction; no tag because M3 ends after Phase 6. Branched `phase/5-advisories` from updated `main`, pushed it, and opened draft [PR #8](https://github.com/irtaza-shahzad/packagescope/pull/8).
- P5.1–P5.8: vetted lodash and minimist metadata, vendored four hash-locked tarballs, recorded four raw npm audit snapshots from temporary lockfile-only projects, built the offline summarizer and `advisory` CLI command, integrated advisory summaries into scans/comparisons, added usage scripts and fixtures, and made `doctor` verify usable snapshots.
- P5.10: updated contracts, target-package description, README, phase checklist, status and changelog. Optional P5.9 (`--fail-on-advisories`) deferred; advisories remain separate from the behaviour verdict.
- Real-package R1–R4 Docker scans each completed with zero findings. The lodash comparison had no action differences or behaviour findings and reported two resolved advisory IDs.

**Commits:** `55e33df` implementation (P5.1–P5.8), plus this documentation/gate commit.

**Files changed:** `src/packagescope/{prep,advisory,analysis,report,sandbox,cli}.py`, `targets/{catalog.json,catalog.lock.json,vendor,advisories,usage}`, `tests/{unit,e2e,fixtures/audit}`, `docs/architecture/{DATA-CONTRACTS,TARGET-PACKAGES}.md`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-5-advisories}.md`, `README.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):**
- `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `144 files already formatted`
- `pytest -q` -> `262 passed, 31 skipped in 15.87s` (Level A, fresh external temp path)
- `pytest --docker tests/integration tests/e2e -q` -> `31 passed in 445.31s (0:07:25)` (Level B; one session)
- `pytest --docker -q` -> `293 passed in 302.54s (0:05:02)` (Level C; one session)
- `packagescope doctor` -> all ten checks PASS, exit 0 (including vendored hashes and four advisory snapshots).
- `packagescope compare lodash@4.17.20 lodash@4.17.21` -> both scans `NO_VIOLATIONS_OBSERVED`, zero findings and complete; `No differences in observed actions.`; advisory delta 0 new / 2 resolved; exit 0.

**Recorded advisory snapshot (npm 10.9.2, 25 Nov 2026 UTC):** `lodash@4.17.20`: one high vulnerable package, four advisory objects; `lodash@4.17.21`: one high vulnerable package, two advisory objects; `minimist@1.2.5`: one critical vulnerable package, one advisory object; `minimist@1.2.8`: zero vulnerable packages and advisories. These are copied from committed raw audit files. The newer lodash version is not advisory-free in this snapshot; the target-package spec was corrected.

**Decisions / spec changes:** DATA-CONTRACTS §6 now permits deriving a GHSA ID from a GitHub advisory URL when npm omits `via.ghsa`; §8 leaves advisory delta lists empty when either snapshot is unavailable. No sandbox flags or verdict rules changed. Phase 5 explicitly authorizes the read-only `npm view` metadata check (also listed in SAFETY-POLICY §1.3); the automatic approval review initially rejected it based on AGENTS.md's shorter list, then permitted it when the exact Phase 5 and safety-policy clauses were supplied. The Windows `npm.cmd` launcher is resolved from PATH; npm's version is read from its installed package metadata without another host npm command.

**Open issues / risks:** None blocking Phase 5. `--fail-on-advisories` remains an optional deferred feature. The first pytest attempt used another account's temp directory and failed at fixture setup; rerunning with a fresh external temp directory passed. Default Docker pipe access was denied by the tool sandbox, so Docker tests ran with elevated sandbox permission.

**Next step:** Owner reviews PR #8 and runs Phase 5 reviewer verification, then merges with a merge commit. Phase 6 starts only after owner approval; no milestone tag is due at Phase 5.

### 2026-11-26 01:10 (UTC+5) — Phase 5 review correction — Phase 5 agent

**Goal of session:** Review PR #8 before the owner-authorized merge and correct any material issue.

**Done:** Found that the host-side `npm view` and `npm pack --ignore-scripts` subprocesses used the repository as their working directory. Changed `prep/vendor.py` so both run from the same temporary preparation directory, with the packed tarball still written to `targets/vendor/`. Strengthened the mocked safety test, updated TARGET-PACKAGES, and pushed `a18b0b2` to PR #8. A live `packagescope prep --skip-advisories` produced the same four vendored SHA-256 hashes and left the lock file unchanged.

**Files changed:** `src/packagescope/prep/vendor.py`, `tests/unit/test_prep_phase5.py`, `docs/architecture/TARGET-PACKAGES.md`, `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):**
- `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `144 files already formatted`
- `pytest -q` -> `262 passed, 31 skipped in 15.43s`
- `pytest --docker tests/integration tests/e2e -q` -> `31 passed in 243.51s (0:04:03)` (one session)
- `pytest --docker -q` -> `293 passed in 251.29s (0:04:11)` (one session, after `a18b0b2`)
- `packagescope prep --skip-advisories` -> exit 0; vendored hashes unchanged.

**Decisions / spec changes:** TARGET-PACKAGES §2 now states that registry metadata and packing run from a temporary preparation directory. No Docker flags, verdicts, advisory data or evaluation ground truth changed.

**Open issues / risks:** The optional P5.9 flag remains deferred. No blocking issue found in the PR review.

**Next step:** Merge PR #8 with a merge commit after its updated CI passes, then branch Phase 6 from updated `main`.

### 2026-11-26 01:16 (UTC+5) — Phase 6 checkpoint — Phase 6 agent

**Goal of session:** Merge reviewed Phase 5 and start report formats on the Phase 6 branch.

**Done:** Merged [PR #8](https://github.com/irtaza-shahzad/packagescope/pull/8) as merge commit `10910c5` after the host-prep correction, 293 full Docker tests and green CI. No tag is due until M3 after Phase 6. Branched and pushed `phase/6-reports` from updated `main`. P6.1 adds JSON Schemas for scan and comparison reports, validates all committed report fixtures, rejects missing required fields, and tests that the scan builder produces byte-identical JSON from fixed inputs. Existing JSON builders needed no contract change.

**Files changed:** `schemas/{report,comparison}.schema.json`, `tests/unit/test_{report_schema,report_determinism}.py`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-6-reports}.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):** `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `146 files already formatted`; `pytest -q` -> `266 passed, 31 skipped in 15.69s`.

**Decisions / spec changes:** Schemas implement DATA-CONTRACTS §7–8 and enforce `NO_VIOLATIONS_OBSERVED` only for complete scans with exit 0. No schema field names or verdict rules changed.

**Open issues / risks:** None for P6.1. Phase 6 Markdown/HTML rendering and fallback outputs remain.

**Next step:** Commit/push P6.1, open the draft Phase 6 PR, then implement P6.2.

### 2026-11-26 — Phase 6 Markdown report checkpoint — Phase 6 agent

**Goal of session:** Publish the first Phase 6 task and render scan evidence in Markdown.

**Done:** Pushed P6.1 as `4b08604` and opened draft [PR #9](https://github.com/irtaza-shahzad/packagescope/pull/9). P6.2 renders the scan contract's section order, separates attempted connections from confirmed deliveries, includes raw evidence locations and coverage, and marks incomplete runs explicitly. Dynamic backtick fences and table escaping keep package text inside Markdown data cells. Added the reviewed S2 golden output.

**Files changed:** `src/packagescope/report/markdown.py`, `tests/unit/test_{markdown,never_clean}.py`, `tests/fixtures/reports/S2.report.md`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-6-reports}.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):** `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `155 files already formatted`; `pytest -q` -> `282 passed, 31 skipped in 29.22s`. Focused Markdown tests: `6 passed`.

**Decisions / spec changes:** No contract field or verdict changes. The readable report distinguishes absent findings on a completed test from absent findings after an incomplete test.

**Open issues / risks:** HTML, comparison rendering, CLI wiring and fallback samples remain on this phase branch.

**Next step:** Commit/push P6.2, then finish P6.3–P6.7 and run the full gate.

### 2026-11-26 15:36 (UTC+5) — Phase 6 readable formats and CLI — Phase 6 agent

**Goal of session:** Finish standalone report renderers and integrate readable formats into CLI workflows.

**Done:** Pushed P6.2 `98b3097`, P6.3 `a96aff3`, and P6.4 `282f0ad` to draft PR #9. Scan HTML escapes package-controlled text, keeps CSS inline and presents evidence in native details blocks. Comparison Markdown/HTML separates added, phase-changed, removed and not-observed actions, findings and advisories. P6.5 adds offline `packagescope report <dir>`, validates format lists, writes MD/HTML by default from scans and comparisons, and points console output to HTML.

**Files changed:** `src/packagescope/{cli.py,report/{markdown,html,files}.py,report/templates}`, `tests/unit/test_{html,comparison_render,report_cli,compare_cli,scan_pipeline}.py`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-6-reports}.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):** `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `155 files already formatted`; `pytest -q` -> `282 passed, 31 skipped in 16.34s`; `pytest --docker -q tests/integration tests/e2e` -> `31 passed in 301.62s (0:05:01)` (one Docker session). Focused rendering/CLI tests: `29 passed`.

**Decisions / spec changes:** CLI-SPEC already specified default `json,md,html`, HTML console links, and offline re-rendering. Existing CLI tests now assert HTML paths and actual MD/HTML artifacts in line with that contract. No sandbox policy or verdict logic changed.

**Open issues / risks:** Fallback samples, final console polish, full Docker gate and owner visual review remain.

**Next step:** Commit/push P6.5, complete P6.6–P6.8, and prepare PR #9 for owner review.

### 2026-11-26 15:49 (UTC+5) — Phase 6 fallback bundle — Phase 6 agent

**Goal of session:** Produce real, offline demo fallback reports for the Phase 6 gate.

**Done:** Pushed P6.5 `27699ef` and P6.6 `e170195`. Ran S1–S4 scans sequentially in Docker, then C1–C3 comparisons from those saved runs. Copied four scan JSON/MD/HTML reports plus manifests and three comparison JSON/MD/HTML reports to `docs/demo/fallback/`. The 14 readable files remained byte-identical after offline re-rendering; all comparison links resolve within the copied bundle. Added a test for this property. S1 was complete with zero findings; S2 and S3 were complete with seven findings each; S4 timed out in use and remained `INCONCLUSIVE` with zero recorded findings. C1–C3 exited 1 due to new findings in the compared versions.

**Files changed:** `docs/demo/fallback/` (26 files including index), `src/packagescope/report/files.py`, `tests/unit/test_fallback_reports.py`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-6-reports}.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):** `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `164 files already formatted`; `pytest -q` -> `283 passed, 31 skipped in 17.23s`; full `pytest --docker -q` -> `314 passed in 282.95s (0:04:42)` (one Docker session). Offline fallback regeneration: `rendered_files=14 changed=0`.

**Decisions / spec changes:** Fallback samples keep the original run directory names so comparison links remain relative and offline re-rendering is byte-identical. Raw traces remain in ignored `runs/fallback-source/`; raw evidence lines are embedded in reports. No ground truth or evaluation threshold changed.

**Open issues / risks:** Owner visual review of S2, S4 and C1 HTML is still required by the Phase 6 gate; final documentation and PR checklist remain.

**Next step:** Commit/push P6.7, finish P6.8, then present PR #9 and the three HTML reports for owner review.

### 2026-11-26 15:52 (UTC+5) — Phase 6 gate handoff — Phase 6 agent

**Goal of session:** Finish Phase 6 documentation and prepare the owner review handoff.

**Done:** Pushed P6.7 `1dc0459`. Updated the root README with report formats and the offline re-render command, and indexed the generated fallback bundle. P6.1–P6.8 are complete. The technical gate passed; the owner must still open S2, S4 and C1 HTML and confirm the two-minute usability check before approving Phase 6. PR #9 is being prepared for review; Phase 7 has not started.

**Files changed:** `README.md`, `docs/README.md`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-6-reports}.md`, `CHANGELOG.md` (earlier Phase 6 task commits contain the renderer and sample changes).

**Commits made:** `4b08604` P6.1, `98b3097` P6.2, `a96aff3` P6.3, `282f0ad` P6.4, `27699ef` P6.5, `e170195` P6.6, `1dc0459` P6.7; this documentation handoff is P6.8.

**Tests / checks run (paste summary lines):** Fresh Level A before P6.8: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `164 files already formatted`; `pytest -q` -> `283 passed, 31 skipped in 18.16s`. Latest full Level C: `pytest --docker -q` -> `314 passed in 282.95s (0:04:42)`.

**Decisions / spec changes:** README and documentation index now describe the implemented report command and existing fallback reports. No contract, safety flag, ground truth or threshold changed.

**Open issues / risks:** Owner visual review of S2, S4 and C1 HTML is pending. Headless Chrome failed to render a screenshot in this tool sandbox (GPU process unusable), and the desktop helper was unavailable; structural, escaping, offline re-render and full Docker tests passed. This does not replace the owner usability check.

**Next step:** Commit/push P6.8, wait for PR #9 CI, mark it ready, and ask the owner to inspect the three HTML reports. After owner approval and merge, tag M3 on `main`; only then start Phase 7.

### 2026-11-26 16:07 (UTC+5) — Windows fallback HTML checkout correction — Phase 7 agent

**Goal of session:** Keep merged Phase 6 passing on the Windows checkout before Phase 7 evaluation.

**Done:** Merged [PR #9](https://github.com/irtaza-shahzad/packagescope/pull/9) at `085d732` after a fresh full Docker run and green CI; pushed M3 tag `v0.3.0`. Created `phase/7-evaluation`, then the first Level A run exposed a Windows line-ending mismatch in committed fallback HTML. The index had LF, but `* text=auto` checked `.html` out as CRLF; the renderer writes LF, so byte-identical re-rendering failed. Added `*.html text eol=lf` and a checkout regression test on a separate fix branch. The staged Phase 7 scenario and ground-truth files were stashed before this correction; no evaluation run has begun.

**Files changed:** `.gitattributes`, `tests/unit/test_repo_hygiene.py`, `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):** Before merge: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `164 files already formatted`; `pytest --docker -q` -> `314 passed in 270.29s (0:04:30)`. Initial Phase 7 Level A: `282 passed, 1 failed, 31 skipped`; failure was `test_fallback_reports_rerender_byte_identically_and_links_resolve` due to CRLF vs LF. Focused tests after correction: `5 passed`. Full Level A after correction: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `164 files already formatted`; `pytest -q` -> `284 passed, 31 skipped in 16.38s`.

**Decisions / spec changes:** Preserve the byte-identical fallback requirement by fixing checkout normalization, not by weakening the test. No sandbox or evaluation expectation changed.

**Open issues / risks:** The fix PR must land on `main` before Phase 7 evaluation. Phase 7 input files remain stashed and uncommitted; no run has used them.

**Next step:** Run Level A, commit/push the fix, open its PR, then resume Phase 7 from the corrected mainline.
### 2026-11-26 16:17 (UTC+5) — Phase 7 ground-truth freeze — Phase 7 agent

**Goal of session:** Review and merge Phase 6 on the owner's instruction, then begin evaluation from a frozen scenario matrix and ground truth.

**Done:** Rechecked PR #9: mergeable, all five remote checks green, report HTML contains S2 evidence and an explicit S4 inconclusive banner. A fresh single full Docker session passed. Merged PR #9 with merge commit `085d732`, fast-forwarded `main`, and pushed annotated M3 tag `v0.3.0` at that commit. Branched and pushed `phase/7-evaluation` from updated `main`. Created `evaluation/scenarios.json` and `evaluation/ground_truth.json` from the pre-existing EVALUATION-PLAN and controlled package source, with C2/C3 signature placeholders expanded. These files precede the first Phase 7 evaluation run.

**Files changed:** `evaluation/{scenarios,ground_truth}.json`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-7-evaluation}.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):** Before PR #9 merge: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `164 files already formatted`; `pytest --docker -q` -> `314 passed in 270.29s (0:04:30)` (one Docker session). PR #10 fix: full Docker suite `315 passed in 302.19s (0:05:02)`. P7.1 Level A after carrying that fix into the phase branch: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `164 files already formatted`; `pytest -q` -> `284 passed, 31 skipped in 27.83s`.

**Frozen input SHA-256:** `evaluation/scenarios.json` = `701fe2355547e25514b061a8b1aeb37fd0bc3787442ac05d9094497eddc5bda1`; `evaluation/ground_truth.json` = `0588a090f13b88d1e6361bede2fcb67e59b6ee19968ab9ce6e0d67f511b14a77`.

**Decisions / spec changes:** Owner delegated PR review and authorized the merge in chat. Browser screenshot helpers were unavailable; the static HTML, report structure, escaped evidence, tests and CI were reviewed. Ground-truth expectations were copied from the evaluation plan and controlled source before evaluation. No thresholds or expected values changed in response to test output.

**Open issues / risks:** Phase 7 runner and metrics remain. Keep Docker scans and test sessions sequential.

**Next step:** Commit/push P7.1, open the draft Phase 7 PR, then implement P7.2–P7.4 before any full evaluation run.

### 2026-11-26 16:22 (UTC+5) — Phase 7 scenario runner — Phase 7 agent

**Goal of session:** Run the frozen scenario matrix repeatedly without overlapping Docker scans.

**Done:** Pushed P7.1 as `2706489` and opened draft [PR #11](https://github.com/irtaza-shahzad/packagescope/pull/11). Fix [PR #10](https://github.com/irtaza-shahzad/packagescope/pull/10) is ready with green CI and 315 full Docker tests; its commit is also in the Phase 7 branch so local tests pass. Added a sequential scenario runner that applies S4/S4b overrides, saves JSON scan reports and manifests, and reuses each repeat's scan results for comparisons. If only a comparison is selected, its missing scans run once as support inputs. Mocked tests verify run order, reuse, selection validation and byte-identical frozen inputs.

**Files changed:** `src/packagescope/evaluation/runner.py`, `tests/unit/test_evaluation_integrity.py`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-7-evaluation}.md`, `CHANGELOG.md`.

**Tests / checks run (paste summary lines):** Focused runner tests: `3 passed`. Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `166 files already formatted`; `pytest -q` -> `287 passed, 31 skipped in 22.54s`.

**Decisions / spec changes:** Runner writes per-scenario JSON snapshots under the evaluation output directory and keeps raw sandbox traces under an ignored `runs/evaluate-*` directory. This follows EVALUATION-PLAN §2 and prevents committing large traces by default. No ground truth or thresholds changed.

**Open issues / risks:** Fix PR #10 awaits owner merge. Metrics, output summaries and the five-repeat run remain.

**Next step:** Commit/push P7.2, then implement metrics and output files before the first evaluation run.
### 2026-11-26 16:30 (UTC+5) — Phase 7 metrics — Phase 7 agent

**Goal of session:** Compute Phase 7 measures from archived reports without changing frozen evaluation inputs.

**Done:** Added detection and false-alarm counts, unexpected findings, incomplete-run handling, verdict/finding/action consistency, timing statistics, independent recorded-audit comparison, comparison assertion checks, and network attempt/delivery summaries. Synthetic tests cover identities, optional rules, wrong clean verdicts, consistency changes and audit mismatches. Ground truth and thresholds remain unchanged.

**Files changed:** `src/packagescope/evaluation/metrics.py`, `tests/unit/test_metrics.py`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-7-evaluation}.md`, `CHANGELOG.md`.

**Commits made:** P7.1 `2706489`, P7.2 `a3723c1`; this entry accompanies P7.3.

**Tests / checks run (paste summary lines):** Focused metrics tests: `7 passed`. Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `168 files already formatted`; `pytest -q` -> `294 passed, 31 skipped in 21.37s`.

**Decisions / spec changes:** Metrics treat C4's empty `must_add` and `must_remove` lists as exact zero and compare recorded advisory summaries directly with the committed raw npm audit JSON. No spec, ground truth, target or safety setting changed.

**Open issues / risks:** Fix PR #10 awaits owner merge. P7.4 output files and the full repeated evaluation remain.

**Next step:** Commit/push P7.3, implement P7.4 CLI and outputs, then perform Docker smoke and the five-repeat evaluation sequentially.
### 2026-11-26 16:40 (UTC+5) — Phase 7 evaluation outputs — Phase 7 agent

**Goal of session:** Expose the evaluator through the CLI and produce all three review outputs.

**Done:** Added `packagescope evaluate` with selectable scenarios/repeats, a timestamped default result directory, source commit and policy/input/image provenance, and a nonempty-directory guard. The evaluator now writes `metrics.json`, `summary.md` with the ten planned sections, `runs.csv` with per-run timings and signature hashes, and archived scenario reports. Target checks distinguish met, missed and not evaluated for subsets. The real Docker smoke test ran S1 and S2 sequentially. Network delivery summaries now follow the delivery's phase, and scan verdict/completeness are checked against frozen expectations.

**Files changed:** `src/packagescope/{cli.py,evaluation/metrics.py,evaluation/outputs.py}`, `tests/{unit/test_metrics.py,e2e/test_evaluate_smoke.py}`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-7-evaluation}.md`, `CHANGELOG.md`.

**Commits made:** P7.3 `f3d2750`; this entry accompanies P7.4.

**Tests / checks run (paste summary lines):** Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `170 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 20.77s`. Docker smoke: `1 passed in 20.16s`. Level B: `pytest --docker -q tests/integration tests/e2e` -> `32 passed in 297.40s (0:04:57)`.

**Decisions / spec changes:** Selected scenario runs label unrelated targets `not evaluated`; a missed selected target yields CLI exit 1. No frozen expectation or threshold changed.

**Open issues / risks:** Fix PR #10 awaits owner merge. The full five-repeat run, miss investigation and Security Analysis remain.

**Next step:** Commit/push P7.4, run the frozen five-repeat evaluation without concurrent scans, and inspect the measured targets.
### 2026-11-26 16:53 (UTC+5) — Phase 7 accepted evaluation — Phase 7 agent

**Goal of session:** Run and archive the five-repeat frozen evaluation.

**Done:** `packagescope doctor` passed all ten checks. `packagescope evaluate --runs 5` ran every scan sequentially and produced 13 scenarios × 5 reports plus support evidence in `evaluation/results/20261126T114152Z/`. Copied all 113 generated files byte-identically to `evaluation/results/final/` and added the first S2/S3 raw install/use traces and collector evidence. Every target check in `metrics.json` is met: detection 1.0, false alarms 0, unexpected findings 0, incomplete handling 10/10, consistency 13/13, audit accuracy 4/4, comparison correctness 20/20 and S3 install findings 0. The conditional miss-investigation task required no correction. Frozen scenario and ground-truth SHA-256 values still match P7.1.

**Files changed:** `evaluation/results/final/`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-7-evaluation}.md`, `CHANGELOG.md`.

**Commits made:** P7.4 `c7a857a`; this entry accompanies P7.5/P7.6.

**Tests / checks run (paste summary lines):** `packagescope doctor` -> ten `[PASS]` checks. `packagescope evaluate --runs 5` -> exit 0; ten target checks `met`. Byte comparison -> `113 source files copied byte-identically; mismatches=[]`. Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `171 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 17.35s`.

**Decisions / spec changes:** Accepted the first complete five-repeat evaluation; no expectation, threshold, scenario or policy changed after the freeze. Retained representative raw trace evidence in final results.

**Open issues / risks:** Fix PR #10 awaits owner merge. Demo fallback refresh and Security Analysis remain.

**Next step:** Run Level A, commit/push results, then refresh fallback and fill the analysis from committed metrics.
### 2026-11-26 16:55 (UTC+5) — Phase 7 offline demo refresh — Phase 7 agent

**Goal of session:** Make demo fallback reports reflect the accepted evaluation run.

**Done:** Replaced the four Phase 6 scan examples and three comparisons with repeat-1 JSON and manifests copied from `evaluation/results/final/`, then rendered Markdown and HTML from those files. Updated the fallback index to link the accepted summary and retained trace evidence. The comparison links resolve to sibling scan reports, and the readable files re-render byte-identically.

**Files changed:** `docs/demo/fallback/`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-7-evaluation}.md`, `CHANGELOG.md`.

**Commits made:** P7.5 `013fbb5`; this entry accompanies P7.7.

**Tests / checks run (paste summary lines):** Focused fallback/hygiene tests: `5 passed in 0.89s`. Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `171 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 16.40s`.

**Decisions / spec changes:** The demo uses only accepted evaluation artifacts; no new sandbox scan was needed. No evaluation data or expectations changed.

**Open issues / risks:** Fix PR #10 awaits owner merge. Security Analysis and the final Phase 7 gate remain.

**Next step:** Run Level A, commit/push the fallback refresh, then fill the analysis directly from the committed metrics.
### 2026-11-26 16:59 (UTC+5) — Phase 7 Security Analysis results — Phase 7 agent

**Goal of session:** Fill the course Security Analysis results with verifiable evaluation measurements.

**Done:** Filled the summary, approach, experimental setup, and results §§5.1–5.9 from `evaluation/results/final/metrics.json`, reports and retained S2/S3 raw traces. The analysis covers detection per expected finding, the use-phase miss of install-only review, false alarms, incomplete handling, repeated-run consistency, network attempts versus confirmed collector delivery, recorded audit accuracy, comparison correctness and the complete timing table. Left the Phase 8 discussion sections for that phase.

**Files changed:** `docs/security/SECURITY-ANALYSIS.md`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-7-evaluation}.md`, `CHANGELOG.md`.

**Commits made:** P7.7 `0151e3a`; this entry accompanies P7.8.

**Tests / checks run (paste summary lines):** Evidence check: timing table byte-identical to committed summary; all ten target checks met; no broken local evidence links. Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `171 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 16.42s`.

**Decisions / spec changes:** No evaluation numbers, thresholds or ground truth were altered. The measured tool version is reported as `0.1.0.dev0`; release versioning remains a Phase 8 matter.

**Open issues / risks:** Fix PR #10 awaits owner merge. Phase 8 discussion paragraphs remain intentionally unfinished; Phase 7 final gate and PR review remain.

**Next step:** Run Level A, commit/push analysis, finish P7.9, run Level C and prepare PR #11 for owner review.
### 2026-11-26 17:06 (UTC+5) — Phase 7 gate handoff — Phase 7 agent

**Goal of session:** Complete the Phase 7 gate and prepare the owner review handoff.

**Done:** P7.1–P7.9 are complete. The accepted five-repeat result bundle is committed under `evaluation/results/final/`, and every target check in its `metrics.json` is met. The Security Analysis results cite committed metrics and raw evidence. Independently spot-checked S2 repeat 1 against frozen ground truth: 7/7 expected findings, complete `REVIEW_REQUIRED` verdict. The full Docker suite passed. PR #11 is prepared for owner review; Phase 8 has not started.

**Files changed:** `docs/plan/{STATUS,WORKLOG,phases/PHASE-7-evaluation}.md`, `CHANGELOG.md` (earlier task commits contain the evaluator, tests, results and analysis).

**Commits made:** `2706489` P7.1, `a3723c1` P7.2, `f3d2750` P7.3, `c7a857a` P7.4, `013fbb5` P7.5/P7.6, `0151e3a` P7.7, `7bec3c2` P7.8; this documentation handoff is P7.9. The Phase 7 branch also contains the separate fix commit `ca1381d` proposed in PR #10.

**Tests / checks run (paste summary lines):** Level A before P7.9: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `171 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 16.79s`. Level B for P7.4: `pytest --docker -q tests/integration tests/e2e` -> `32 passed in 297.40s (0:04:57)`. Level C: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `171 files already formatted`; `pytest --docker -q` -> `326 passed, 1 skipped in 272.66s (0:04:32)`. Reviewer verification: `packagescope evaluate --runs 5` -> exit 0, ten targets met; S2 repeat-1 spot-check -> 7/7 frozen findings, complete `REVIEW_REQUIRED`.

**Decisions / spec changes:** No spec, ground truth, threshold, policy or sandbox flag changed after evaluation. The recorded results do not generalize beyond the selected packages and exercised functions.

**Open issues / risks:** [Fix PR #10](https://github.com/irtaza-shahzad/packagescope/pull/10) remains green and mergeable but unmerged pending owner authorization; merge it before PR #11 so Windows `main` stays green. Phase 7 PR #11 requires owner review and merge. M4 tag `v0.9.0` follows that merge.

**Next step:** Commit/push P7.9, update PR #11 checklist and mark it ready. Stop before Phase 8 until the owner approves the merge.
### 2026-11-26 17:30 (UTC+5) — Windows fix merge and Phase 7 reconciliation — Phase 7 agent

**Goal of session:** Merge the owner-authorized Windows checkout fix and keep Phase 7's ready PR based on the updated mainline.

**Done:** Re-read the Phase 7 status and workflow, reviewed PR #10's final diff and confirmed its 3.11/3.13 CI and GitGuardian checks were green. With the owner's explicit chat approval, merged [PR #10](https://github.com/irtaza-shahzad/packagescope/pull/10) using a merge commit (`b976074`), switched to `main` and pulled it fast-forward. Brought updated `main` into `phase/7-evaluation` without rewriting history; the merge was conflict-free and did not change the Phase 7 code tree. PR #11 remains the ready Phase 7 review handoff.

**Files changed:** `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`; the merge also records the updated `main` ancestry on `phase/7-evaluation`.

**Commits made:** PR #10 merge `b976074`; this entry accompanies the Phase 7 reconciliation merge commit.

**Tests / checks run (paste summary lines):** PR #10's full Docker gate before merge: `315 passed in 302.19s`; green remote CI on Python 3.11 and 3.13. Phase 7 Level A after bringing in `main`: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `171 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 22.62s`. Phase 7's prior full Docker gate remains `326 passed, 1 skipped in 272.66s`; the merge introduced no code-tree changes.

**Decisions / spec changes:** The owner explicitly authorized the PR #10 merge in chat. No evaluation inputs, results, specs, policy or sandbox flags changed.

**Open issues / risks:** Phase 7 PR #11 awaits owner review and merge. The M4 tag `v0.9.0` follows that merge.

**Next step:** Commit/push this reconciliation, confirm PR #11 remains green and mergeable, then stop before Phase 8 until the owner approves it.
### 2026-11-27 03:19 (UTC+5) — Phase 7 final review correction — Phase 7 agent

**Goal of session:** Review the ready Phase 7 PR, merge it if clean, then start Phase 8 under the owner's explicit chat approval.

**Done:** Final review found that the CLI printed target checks without the metrics table required by CLI-SPEC, and the generated scenario summary omitted the expected finding count required by EVALUATION-PLAN §6. Added the console metrics table and expected-versus-observed columns, regenerated only the presentation summary from the committed metrics, and extended the Docker smoke test. No scenario, ground truth, metric value, threshold, sandbox flag or raw result changed.

**Files changed:** `src/packagescope/{cli.py,evaluation/outputs.py}`, `tests/e2e/test_evaluate_smoke.py`, `evaluation/results/final/summary.md`, `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`.

**Commits made:** This review correction is pending commit.

**Tests / checks run (paste summary lines):** Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `171 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 31.10s`. Level B: `pytest --docker -q tests/integration tests/e2e` -> `32 passed in 322.57s (0:05:22)`. Full Level C is required again before the PR merge.

**Decisions / spec changes:** The implementation now follows the existing output contracts; no spec change was needed. The owner explicitly authorized merging PR #11 if the final review and tests pass.

**Open issues / risks:** PR #11 must pass the fresh full Docker gate and remote CI after this correction.

**Next step:** Commit/push the correction, rerun Level C, update PR #11's checklist and merge if green; then tag M4 and start Phase 8.
### 2026-11-27 03:27 (UTC+5) — Phase 7 corrected gate — Phase 7 agent

**Goal of session:** Verify the final output-spec correction before the owner-authorized PR #11 merge.

**Done:** Pushed correction `959290e`; it adds the console metrics table and expected/observed finding counts without changing ground truth or measured values. The full Docker suite and all five fresh GitHub checks passed, and PR #11 remains mergeable. The accepted five-repeat result bundle and ten target checks remain unchanged.

**Files changed:** `docs/plan/{STATUS,WORKLOG}.md` (the correction itself is in `959290e`).

**Commits made:** `959290e` final output-spec correction; this gate record accompanies a documentation commit.

**Tests / checks run (paste summary lines):** Level A before this gate-record commit: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `171 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 18.80s`. Level B: `pytest --docker -q tests/integration tests/e2e` -> `32 passed in 322.57s (0:05:22)`. Level C: `pytest --docker -q` -> `326 passed, 1 skipped in 317.62s (0:05:17)`. GitHub CI on Python 3.11 and 3.13 plus GitGuardian all successful.

**Decisions / spec changes:** No spec change; the implementation now matches the existing CLI and evaluation output contracts. The owner explicitly authorized merging if the PR is clean and tests pass.

**Open issues / risks:** None in the Phase 7 gate. M4 tag must be pushed after the merge.

**Next step:** Commit/push this gate record, update PR #11's Level C line, merge with a merge commit, tag M4, and start Phase 8.
### 2026-11-27 03:32 (UTC+5) — Phase 7 merge and Phase 8 setup guide — Phase 8 agent

**Goal of session:** Merge clean Phase 7 under the owner's approval, tag M4 and begin release documentation.

**Done:** Final PR #11 review found two presentation gaps and corrected them in `959290e`: the CLI now prints metrics and the scenario summary shows expected and observed findings. Fresh Level B and C passed, remote CI was green, and the owner had explicitly authorized a clean merge. Merged [PR #11](https://github.com/irtaza-shahzad/packagescope/pull/11) as `353699f`, fast-forwarded `main`, pushed annotated M4 tag `v0.9.0`, and created/pushed `phase/8-release` from that mainline. Wrote the Windows setup guide and corrected `scripts/setup.ps1` to explain that activation must be run separately in the calling terminal.

**Files changed:** `docs/guides/SETUP.md`, `scripts/setup.ps1`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-8-release}.md`, `CHANGELOG.md`. Prior Phase 7 correction touched CLI, output renderer, smoke test and final summary.

**Commits made:** `959290e` Phase 7 presentation fix, `6d77f4f` Phase 7 gate record, `353699f` PR #11 merge; this entry accompanies P8.1.

**Tests / checks run (paste summary lines):** Phase 7 corrected Level B `32 passed in 322.57s`; Level C `326 passed, 1 skipped in 317.62s`; all five GitHub checks green. P8.1 Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `172 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 19.41s`.

**Decisions / spec changes:** The M4 tag follows ROADMAP and the Phase 7 exit milestone. Setup guide keeps host package execution forbidden and explains the internal Docker network. No architecture or safety flag changed.

**Open issues / risks:** Phase 8 remaining tasks include usage and architecture docs, demo script, rehearsals, release hygiene and submission package. The setup guide has not yet been verified in a fresh clone; that is P8.7.

**Next step:** Commit/push P8.1, open the draft Phase 8 PR, then implement P8.2 usage guide.

### 2026-11-27 10:25 (UTC+5) — Phase 8 as-built architecture — Phase 8 agent

**Goal of session:** Continue Phase 8 work that does not require the usage-guide screenshot.

**Done:** Confirmed P8.1 was pushed as `c4f6d14` and draft PR #12 exists. Revised the architecture from design baseline to as-built: corrected module names, described the sequential evaluation flow, updated the diagrams, and recorded the actual strace hardening and output-mount limitation. Linked the established ADRs and threat model. No code, sandbox flag, evaluation input or measured result changed.

**Files changed:** `docs/architecture/ARCHITECTURE.md`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-8-release}.md`, `CHANGELOG.md`.

**Commits made:** P8.1 `c4f6d14`; this entry accompanies P8.3.

**Tests / checks run (paste summary lines):** Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `172 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 33.08s`.

**Decisions / spec changes:** P8.2's screenshot is deferred while browser capture is unavailable; the rest of the Phase 8 documentation can proceed.

**Open issues / risks:** P8.2 still needs an annotated report screenshot. The previous browser capture attempt stopped because Computer Use could not verify the current browser URL on Windows.

**Next step:** Run Level A, commit/push P8.3, then complete the Security Analysis discussion.

### 2026-11-27 10:28 (UTC+5) — Phase 8 Security Analysis discussion — Phase 8 agent

**Goal of session:** Complete the course security-analysis deliverable without changing frozen measurements.

**Done:** Filled the problem/goals, PackageScope's own security, limitations, lessons and future-work sections. The discussion distinguishes a network attempt from confirmed delivery, explains trace tampering and sandbox-detection residual risks, and limits the evaluation conclusions to exercised functions and the selected host. Verified every local evidence link resolves and no `_TBD` placeholder remains. No evaluation number, ground truth, policy, target or sandbox flag changed.

**Files changed:** `docs/security/SECURITY-ANALYSIS.md`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-8-release}.md`, `CHANGELOG.md`.

**Commits made:** P8.3 `af1959f`; this entry accompanies P8.4.

**Tests / checks run (paste summary lines):** Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `172 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 20.16s`. Documentation link check: `Security Analysis local links resolve; no unfinished placeholders`.

**Decisions / spec changes:** No new claims of measured performance were added; measurements remain those in `evaluation/results/final/`. Residual risks follow the existing threat model.

**Open issues / risks:** The usage guide still lacks the annotated screenshot; other release tasks are independent of browser capture.

**Next step:** Run Level A, commit/push P8.4, then continue Phase 8 demo and usage work.

### 2026-11-27 10:32 (UTC+5) — Phase 8 fallback completion — Phase 8 agent

**Goal of session:** Complete the offline demo evidence set from the accepted evaluation.

**Done:** Copied R1's repeat-1 `report.json` and `manifest.json` byte-identically from `evaluation/results/final/`, rendered its Markdown and HTML without executing the target package, and copied the accepted evaluation summary. Existing S1–S4 and C1–C3 readable reports were already refreshed in Phase 7. Checked that all eight fallback scenarios have JSON, Markdown and HTML and that the copied evidence hashes match the final bundle.

**Files changed:** `docs/demo/fallback/`, `tests/unit/test_fallback_reports.py`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-8-release}.md`, `CHANGELOG.md`.

**Commits made:** P8.4 `d9b12aa`; this entry accompanies P8.6.

**Tests / checks run (paste summary lines):** The first Level A run found the old fallback test's four-scan count (`1 failed, 293 passed, 33 skipped`); updated it for the new R1 requirement and added byte-identity assertions. Focused test: `1 passed in 0.81s`. Final Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `174 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 15.17s`. Level B: `pytest --docker -q tests/integration tests/e2e` -> `32 passed in 296.08s (0:04:56)`. Evidence check: `8 fallback scenarios have JSON/MD/HTML; R1 evidence and summary match final results`.

**Decisions / spec changes:** No frozen result was edited. The added readable files were rendered from the copied JSON by `packagescope report`.

**Open issues / risks:** P8.2's annotated screenshot remains deferred; the saved reports are available for the demo helper.

**Next step:** Run Level A, commit/push P8.6, then implement `scripts/demo.ps1`.

### 2026-11-27 10:49 (UTC+5) — Phase 8 demo helper — Phase 8 agent

**Goal of session:** Make the in-class sequence executable and provide a Docker-free fallback.

**Done:** Added `scripts/demo.ps1` with presenter pauses, live C1/C2/S4/R1/advisory/evaluation sequence, HTML report opening, `-Preflight` doctor plus benign warm-up scan, and `-Fallback` opening the committed S1–S4, C1–C3, R1 and summary files. The script checks expected exit codes and reported paths. PowerShell parsing passed. Mocked report opening and prompts proved the fallback visits nine existing files without invoking CLI or Docker. Actual preflight passed all ten doctor checks and a benign scan in 13.59 s. A live rehearsal with only browser opening and prompts mocked completed in 86.08 s, produced the expected verdicts, and resolved all five live report paths. Scans ran sequentially.

**Files changed:** `scripts/demo.ps1`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-8-release}.md`, `CHANGELOG.md`.

**Commits made:** P8.6 `38b5ba2`; this entry accompanies P8.5.

**Tests / checks run (paste summary lines):** Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `174 files already formatted`; `pytest -q` -> `294 passed, 33 skipped in 16.82s`. PowerShell parser: `PowerShell syntax valid`. Fallback dry run: nine existing files opened through a stub. Preflight: ten `[PASS]` checks and one completed benign scan. Live rehearsal: `LIVE_DEMO_SECONDS=86.08; REPORTS=5` with expected C1/C2 review, S4 inconclusive, R1 no behavioural findings and recorded advisory.

**Decisions / spec changes:** Expected CLI exit 1 for finding-bearing comparisons and exit 3 for the timeout are treated as successful demo outcomes, not errors. The fallback does not require a virtual environment.

**Open issues / risks:** Actual GUI `Start-Process` opening with Docker stopped is still an exit-gate rehearsal; browser capture is currently unavailable for P8.2. The live C1 run listed six added actions, including the postinstall shell, while the frozen evaluation asserts the five required malicious action signatures; no ground truth or metric was changed.

**Next step:** Run Level A, commit/push P8.5, then finish the usage guide text and release hygiene.

### 2026-11-27 11:08 (UTC+5) — Phase 8 environment command regression — Phase 8 agent

**Goal of session:** Verify every command before documenting it in the usage guide.

**Done:** Re-ran `packagescope prep` successfully with script-disabled host operations; the first sandboxed attempt failed with an `EPERM` accessing Node's installation path, so it was repeated with permitted terminal access. A cached `env build` succeeded, then `env down` removed the PackageScope network. `env up` exposed a bug: Docker 29 returns `network packagescope-net not found`, which the wrapper did not recognize as an absent network. Added the exact missing-network pattern, unit tests for this wording and unrelated errors, and a Docker regression for `env down` followed by `env up`. The real command then created the internal network and `doctor` passed all ten checks. No sandbox flag or network isolation changed.

**Files changed:** `src/packagescope/sandbox/docker.py`, `tests/{unit/test_docker_wrapper.py,integration/test_network.py}`, `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`.

**Commits made:** P8.5 `93ca383`; this entry accompanies the P8.7 rehearsal fix.

**Tests / checks run (paste summary lines):** Focused unit: `14 passed in 1.92s`; focused Docker network integration: `3 passed in 5.77s`; real `packagescope env up` -> `network packagescope-net (internal) created`; `packagescope doctor` -> ten `[PASS]` checks. Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `174 files already formatted`; `pytest -q` -> `296 passed, 34 skipped in 16.95s`. Level B: `pytest --docker -q tests/integration tests/e2e` -> `33 passed in 278.14s (0:04:38)`.

**Decisions / spec changes:** Existing CLI-SPEC requires `env up` to create an absent internal network; the fix restores that behavior. No spec change or ADR needed.

**Open issues / risks:** Fresh-clone and Wi-Fi-off rehearsals are still pending. The usage guide screenshot remains deferred.

**Next step:** Run Level A and Level B sequentially, commit/push the fix, then continue usage documentation.

### 2026-11-28 19:03 (UTC+5) — Phase 8 usage and release candidate — Phase 8 agent

**Goal of session:** Resume the interrupted usage-guide and release-hygiene work without waiting for browser capture.

**Done:** Wrote `USAGE.md` with actual console excerpts captured from version/help, environment commands, prep/list, scan/compare, advisory/report and a one-scenario evaluation. Added a report-reading map, exit codes, dependency-free catalog extension and policy customization. Bumped both package version strings to `1.0.0`, refreshed the README quick start and guide links, and started the `[1.0.0]` changelog section. Removed the old unused CLI stub dispatch and the advertised but inactive `--fail-on-advisories` option; updated CLI-SPEC and parser tests in the same change. Historical evaluation manifests retain the version used when those results were measured.

**Files changed:** `docs/guides/USAGE.md`, `README.md`, `CHANGELOG.md`, `pyproject.toml`, `src/packagescope/{__init__.py,cli.py}`, `tests/unit/test_cli_smoke.py`, `docs/architecture/CLI-SPEC.md`, `docs/plan/{STATUS,WORKLOG}.md`.

**Commits made:** P8.7 network fix `86e9ae8`; this entry accompanies the usage/release-candidate commit.

**Tests / checks run (paste summary lines):** Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `175 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 24.08s`. First Level B attempt hit a transient local `docker inspect` timeout (15 s) in the shared C1–C3/self-compare fixture: `29 passed, 4 errors in 630.69s`. `packagescope doctor` then passed all ten checks, and the isolated fixture passed `4 passed in 96.78s`. Full Level B retry: `pytest --docker -q tests/integration tests/e2e` -> `33 passed in 767.89s (0:12:47)`. Prior real commands used in the guide: `packagescope prep` exit 0; `env build/down/up/status` and `doctor` exit 0 after the network fix; `evaluate --runs 1 --scenarios S1` exit 0. README and usage local links resolve.

**Decisions / spec changes:** The unused advisory-threshold flag was a proposed Could option; it never changed behavior, so it was removed from CLI help and CLI-SPEC rather than implying an effect. The screenshot is still required before P8.2/P8.8 can be ticked complete.

**Open issues / risks:** P8.2 lacks its annotated screenshot; P8.8 lacks README screenshots. Fresh-clone and Wi-Fi-off rehearsals, actual GUI fallback, Level C and owner release approval remain.

**Next step:** Run documentation and Level A checks, commit/push this release-candidate work, then continue independent Phase 8 tasks.

### 2026-11-28 19:15 (UTC+5) — Phase 8 fresh-clone rehearsal and traceability — Phase 8 agent

**Goal of session:** Verify a remote fresh clone in a path with spaces and make remaining deliverables visible.

**Done:** Pushed release-candidate commit `0615d1a`. Cloned `phase/8-release` from the private GitHub remote into ignored `runs/release clone with spaces/`. Followed SETUP.md: `scripts/setup.ps1` created a separate venv and reported `packagescope 1.0.0`; image build, internal network, script-disabled `prep`, and all ten `doctor` checks passed. The first benign scan completed, then the live demo ran C1, C2, S4, R1 and advisory sequentially with prompts/browser opening stubbed; all five report files existed. The demo CLI portion took 107.99 s. Rehearsed `-Fallback` with Docker/CLI absent from PATH and stubbed desktop opening; it resolved all nine committed files. Filled proposal/course traceability statuses: implemented rows `done`, P31 and owner-dependent B6–B8 `partial`, B9 `n/a`. Ticked only confirmed submission checklist items.

**Files changed:** `docs/requirements/TRACEABILITY.md`, `docs/deliverables/SUBMISSION-CHECKLIST.md`, `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`.

**Commits made:** P8.2/P8.8 release-candidate progress `0615d1a`; this entry accompanies the P8.7/P8.9 evidence update.

**Tests / checks run (paste summary lines):** Fresh clone setup exit 0; `packagescope doctor` ten `[PASS]`; first scan exit 0; `FRESH_CLONE_DEMO_SECONDS=107.99; REPORTS=5` with expected C1/C2 review, S4 inconclusive, R1 recorded advisory; fallback without Docker CLI on PATH resolved 9 reports. Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `175 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 23.67s`.

**Decisions / spec changes:** This was an online command rehearsal, not the required Wi-Fi-off test. Browser launches were stubbed because the prior Computer Use capture was blocked. P31 remains partial until the owner merges and tags the release; B6–B8 remain owner-dependent.

**Open issues / risks:** P8.7 still needs Wi-Fi-off and owner fresh-clone verification; P8.2 needs an annotated screenshot; P8.5 fallback still needs actual GUI opening with Docker stopped. Level C and submission are pending.

**Next step:** Run Level A, commit/push the evidence update, inspect PR #12, then complete or hand off the remaining release gates.

### 2026-11-28 19:50 (UTC+5) — Phase 8 release verification — Phase 8 agent

**Goal of session:** Verify the release evidence and run the full Docker gate before the remaining desktop and offline rehearsals.

**Done:** Corrected the human demo script's S2 F-001 relative time from `+1.2 s` to the committed `+2.5458 s`; repaired a Security Analysis line wrap. Verified the Security Analysis metadata, totals, all 45 timing rows, 14 finding rows, six network rows, four audit checks and ten incomplete verdicts against `evaluation/results/final/metrics.json`. The release archive built from `HEAD` contains 549 entries and excludes `.venv/`, `runs/` and `targets/dist/`. Ran the usage guide's copied-policy scan (expected exit 1, complete `REVIEW_REQUIRED`) and saved-report re-render (exit 0). GitHub PR #12 is mergeable, and its Python 3.11/3.13 CI and GitGuardian checks are green.

**Files changed:** `docs/demo/DEMO-SCRIPT.md`, `docs/security/SECURITY-ANALYSIS.md`, `docs/deliverables/SUBMISSION-CHECKLIST.md`, `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`.

**Commits made:** Prior release progress `ed85885`; this entry accompanies the verification commit.

**Tests / checks run (paste summary lines):** Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `175 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 30.40s`. Level C: `pytest --docker -q` -> `330 passed in 459.46s (0:07:39)`. Numbers integrity script -> `INTEGRITY: metadata, totals, 45 timing rows, 14 detection rows, 6 network rows, 4 audits, 10 incomplete verdicts match committed metrics`. Candidate archive -> `ARCHIVE: 549 entries, 1816118 bytes; banned paths: []`. Usage examples -> `DOC_COMMAND_EXITS scan=1 report=0`.

**Decisions / spec changes:** The corrected demo time is directly from saved S2 `report.json` F-001. No architecture, sandbox or evaluation contract changed. The candidate archive is not the final tagged archive.

**Open issues / risks:** Annotated Edge screenshot, real Wi-Fi-off rehearsal, actual GUI fallback with Docker stopped, owner-run fresh clone, final tag/archive and submission remain. PR #12 stays draft until the phase gate passes.

**Next step:** Run Level A, commit/push this verification record, retry the Edge screenshot, and coordinate the two physical rehearsals.

### 2026-11-28 20:06 (UTC+5) — Phase 8 desktop rehearsals — Phase 8 agent

**Goal of session:** Exercise the fallback with Docker actually stopped and time the live GUI demo and preflight.

**Done:** Opened the committed S2 report in Microsoft Edge and verified its verdict, seven finding rows, relative times, evidence anchors, network attempts, confirmed delivery and coverage. The Computer Use capture path timed out twice, so the required annotated screenshot is still missing. Stopped Docker Desktop, confirmed `docker desktop status` could not retrieve a running state, ran `scripts/demo.ps1 -Fallback` with real `Start-Process` calls for all nine saved files, then restarted Docker Desktop and confirmed `Status running`. The first rehearsal wrapper stopped and restarted Docker but exited before fallback because it incorrectly treated the expected stopped status as failure; the corrected run completed. A subsequent full live script run opened all five report files in Edge and completed in 169.14 s. Preflight passed all ten doctor checks plus the benign warm-up scan in 22.34 s.

**Files changed:** `docs/deliverables/SUBMISSION-CHECKLIST.md`, `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`.

**Commits made:** Verification commit `f998598` pushed before these desktop rehearsals; this entry accompanies the rehearsal commit.

**Tests / checks run (paste summary lines):** Fallback: `DOCKER_STOPPED_STATUS_EXIT=1`, nine `Opening` lines, `FALLBACK_REHEARSAL_COMPLETE`, `DOCKER_RESTART_EXIT=0`, follow-up `docker desktop status` -> `Status running`. Live demo: C1/C2 `REVIEW_REQUIRED`, S4 `INCONCLUSIVE`, R1 `NO_VIOLATIONS_OBSERVED` with one recorded advisory; `LIVE_GUI_DEMO_SECONDS=169.14`. Preflight: ten `[PASS]`, benign scan `NO_VIOLATIONS_OBSERVED`, `PREFLIGHT_SECONDS=22.34`. Latest full suite remains `330 passed in 459.46s (0:07:39)` on the same code state.

**Decisions / spec changes:** The Edge browser page rendered the committed report correctly; a browser image was not fabricated when capture failed. Docker Desktop was restored to running. No specs changed.

**Open issues / risks:** Owner-saved Edge screenshot for P8.2/P8.8, real Wi-Fi-off demo for P8.7, owner-run fresh clone, final tag/archive and Classroom/Sheet submissions remain. PR #12 remains draft.

**Next step:** Run Level A, commit/push the rehearsal evidence, update PR #12 with Level C and timing, then complete remaining owner-coordinated gates.

### 2026-11-28 20:30 (UTC+5) — Phase 8 screenshots and practical offline gate — Phase 8 agent

**Goal of session:** Finish the owner-requested presentable release checks without switching off the laptop's Wi-Fi.

**Done:** Ran the complete demo with `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY` and `npm_config_registry` pointed at unreachable `127.0.0.1:9`, after verifying `packagescope-net` has `Internal=true`. All scenarios produced the expected verdicts in 109.15 s; `doctor` under the same settings passed ten checks. Wi-Fi remained on, so this tests registry independence through those settings, not every possible direct host-network path. The owner agreed this practical rehearsal could replace the physical Wi-Fi-off check. Used installed Microsoft Edge with a temporary profile to capture the committed S2 report and C1 comparison HTML. Created a numbered S2 annotation without changing the report pixels or text; visually checked both 1400x1100 images and linked them from USAGE.md and README. Completed P8.2, P8.7, P8.8 and implementation traceability P8.9. Clarified the Phase 8 exit sequence so post-merge tag/Classroom actions are not circular pre-merge requirements.

**Files changed:** `README.md`, `docs/guides/USAGE.md`, three PNGs in `docs/guides/`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-8-release}.md`, `docs/requirements/TRACEABILITY.md`, `docs/deliverables/SUBMISSION-CHECKLIST.md`, `CHANGELOG.md`.

**Commits made:** Desktop rehearsal evidence `227210a` pushed; this entry accompanies the final screenshot and gate commit.

**Tests / checks run (paste summary lines):** Registry-sink demo: Docker network inspect -> `true`; C1/C2 `REVIEW_REQUIRED`, S4 `INCONCLUSIVE`, R1 `NO_VIOLATIONS_OBSERVED` with one recorded advisory; `REGISTRY_BLOCKED_DEMO_SECONDS=109.15`. Registry-sink `doctor`: ten `[PASS]`. Image checks: three 1400x1100 PNGs, each below 200 KB; README/USAGE image links resolve. Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `175 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 18.97s`. Final Level C on this documentation/image state: `pytest --docker -q` -> `330 passed in 313.96s (0:05:13)`.

**Decisions / spec changes:** By owner direction, P8.7/T-P8-04 now uses unreachable registry/proxy endpoints with Wi-Fi on. This is a rehearsal constraint change, not a sandbox isolation change; the Docker network remains internal. P8.9 treats owner course-submission rows as pending handoff, while implementation Must rows are complete. T-P8-08 separates the pre-merge package check from post-merge tag and submission actions. No evaluation ground truth, metric, verdict rule or security limit changed.

**Open issues / risks:** Owner review/merge, `v1.0.0` tag, final tagged archive, course Google Sheet/Classroom submission, viva personalization and optional recording remain. The owner should still rehearse a fresh clone for presentation readiness.

**Next step:** Run Level A once more after this record, commit/push, wait for CI, mark PR #12 ready, then finish authorized merge and release packaging.

### 2026-11-28 20:40 (UTC+5) — Phase 8 merge and release record — Phase 8 agent

**Goal of session:** Merge the passing Phase 8 PR and prepare an accurate final release record before tagging.

**Done:** Ran Level A again after the final Phase 8 evidence record, committed and pushed the three Edge screenshots and gate updates as `c899ed5`, updated the PR checklist, and reviewed the implementation diff. All Python 3.11/3.13 and GitGuardian checks passed on that head. Marked PR #12 ready and merged it with a merge commit `4f49772` under the owner's standing instruction to merge clean, fully tested PRs. Pulled `main` and created `phase/8-release-finalize` for the release status/changelog update, keeping changes off `main` until review.

**Files changed:** `CHANGELOG.md`, `README.md`, `docs/plan/{STATUS,WORKLOG}.md`, `docs/deliverables/SUBMISSION-CHECKLIST.md`.

**Commits made:** Phase 8 gate `c899ed5` (pushed); PR #12 merge `4f49772`; this entry accompanies the release-record follow-up commit.

**Tests / checks run (paste summary lines):** Final Phase 8 Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `175 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 20.55s`. Final Phase 8 Level C: `pytest --docker -q` -> `330 passed in 313.96s (0:05:13)`. PR #12 CI: two Python 3.11 and two Python 3.13 jobs passed; GitGuardian passed. Release-record Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `175 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 22.55s`.

**Decisions / spec changes:** Phase 8 is Done because its PR was merged after owner authorization. The release tag and archive are post-merge steps; they remain pending until this follow-up record reaches `main`. The screenshot and network-rehearsal limitations remain documented.

**Open issues / risks:** Tag `v1.0.0`, final tagged archive and CI on `main` remain. The owner must complete the course Sheet/Classroom entries and rehearse the viva; those actions are not claimed complete.

**Next step:** Run Level A, commit/push this record, open and merge its passing PR, then tag and inspect the final archive.

### 2026-11-29 15:48 (UTC+5) — PackageScope 1.0.0 release handoff — Phase 8 agent

**Goal of session:** Publish the final milestone and leave a checked submission package for the owner.

**Done:** Updated the release date to 29 Nov in PR #13, reran Level A, and pushed `7f49083`. Its Python 3.11/3.13 CI and GitGuardian checks passed, so PR #13 was marked ready and merged as `6cfbb74` under the owner's clean-PR authorization. Created and pushed annotated tag `v1.0.0` on that merge commit. Confirmed the remote tag and `main` CI success. Built `runs/PackageScope-v1.0.0.zip` from the tag: 552 entries, 2,060,400 bytes, SHA-256 `3d7a416c8a56bd518d47857850d1f5c582e5729987fc9c6421aba4226125ecf5`. It contains the source, guides, security analysis and report screenshots, and excludes `.venv/`, `runs/` and `targets/dist/`. Started a final status follow-up branch to record these post-tag facts.

**Files changed:** `CHANGELOG.md`, `docs/plan/{STATUS,WORKLOG,phases/PHASE-8-release}.md`, `docs/deliverables/SUBMISSION-CHECKLIST.md`.

**Commits made:** Release record `f742070`, release date `7f49083`, PR #13 merge `6cfbb74`; this entry accompanies the post-tag handoff commit.

**Tests / checks run (paste summary lines):** Release-date Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `175 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 36.06s`. Handoff Level A: `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `175 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 35.91s`. Full Docker gate on the same release code: `pytest --docker -q` -> `330 passed in 313.96s (0:05:13)`. PR #13 Python 3.11/3.13 CI and GitGuardian all passed. `main` CI at `6cfbb74` completed successfully. Archive verification -> `ARCHIVE_ENTRIES 552`, `BANNED []`, `MISSING []`.

**Decisions / spec changes:** The physical Wi-Fi-off test remains replaced by the documented registry/proxy sink rehearsal by owner direction. The optional PDF and recording are not release gates. Course Sheet/Classroom submission and in-person preparation are owner actions and remain unchecked.

**Open issues / risks:** The repository is private; the owner must ensure the instructor can access it if submitting a link. Course Sheet/Classroom confirmation and personal viva rehearsal are outstanding.

**Next step:** Run Level A, commit/push this handoff, merge its passing PR, then give the owner the archive path and exact setup/demo commands.

### 2026-11-30 22:53 (UTC+5) — Public profile cleanup

**Goal of session:** Remove personal/course attribution and development-process references from the public README and GitHub description, and keep the local operating instructions out of future commits.

**Done:** Rewrote the README introduction and removed its agent-facing section. Replaced the GitHub repository description with product-only text. Added `AGENTS.md` to `.gitignore`, removed it from Git tracking with `git rm --cached`, and confirmed its local copy remains. Removed its link from the documentation index and its entry from the repository layout.

**Files changed:** `README.md`, `.gitignore`, `AGENTS.md` (tracking removal only), `docs/README.md`, `docs/architecture/REPOSITORY-LAYOUT.md`, `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`; GitHub repository description.

**Commits made:** This entry accompanies the public-profile cleanup commit and PR.

**Tests / checks run (paste summary lines):** `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `174 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 29.51s`. Verified the README, documentation index and repository layout have no match for the removed roll/course/agent labels. Verified `AGENTS.md` remains on disk.

**Decisions / spec changes:** Original course materials in `docs/course/`, other internal planning records, the already-published `v1.0.0` tag and Git history are preserved. An ignore rule prevents future tracking; it cannot erase past commits.

**Open issues / risks:** Historical commits and internal records still contain earlier attribution. Removing those from all history would require a separate history rewrite and would invalidate existing tag and PR references.

**Next step:** Run Level A, commit/push, check CI and merge the cleanup PR.

### 2026-12-01 08:26 (UTC+5) — Beginner presentation guide

**Goal of session:** Make the live demo understandable to a teacher, TA and class with no prior knowledge of PackageScope.

**Done:** Rewrote `docs/demo/DEMO-SCRIPT.md` as a 10–15 minute spoken walkthrough. It now defines npm, advisories, sandbox and strace; explains the motivation and existing tools; tells the presenter what to show and say for each live scenario; distinguishes attempts from confirmed local delivery; explains verdicts, measured results, limits, deliverables and fallback actions. The executable `scripts/demo.ps1` and evaluation evidence are unchanged.

**Files changed:** `docs/demo/DEMO-SCRIPT.md`, `docs/plan/{STATUS,WORKLOG}.md`, `CHANGELOG.md`.

**Commits made:** This entry accompanies the presentation-guide commit.

**Tests / checks run (paste summary lines):** `ruff check .` -> `All checks passed!`; `ruff format --check .` -> `174 files already formatted`; `pytest -q` -> `297 passed, 33 skipped in 30.84s`. The scenario order and expected verdicts were checked against `scripts/demo.ps1` and the committed evaluation summary.

**Decisions / spec changes:** The guide targets 10–15 minutes, including the live commands. It describes the CLI and generated HTML reports as the interface and does not imply a web dashboard. No code or security contract changed.

**Open issues / risks:** The presenter should rehearse aloud; live scan times and questions can vary. Saved reports remain the fallback.

**Next step:** Run Level A, commit/push, update the PR, verify CI and merge if green.
