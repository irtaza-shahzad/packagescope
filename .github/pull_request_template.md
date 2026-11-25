## Phase

Phase <n> — <name> ([phase file](../docs/plan/phases/))

## Summary

<!-- What this PR delivers, in 2-4 sentences. -->

## Gate checklist

- [ ] Branch is `phase/<n>-<slug>` from the latest `main`; history is task-sized commits (one per `P<n>.<m>`, or at least hourly), each with a `Checks:` line ([GIT-WORKFLOW](../docs/plan/GIT-WORKFLOW.md) §2–3)
- [ ] Head commit is not `wip:`; nothing force-pushed or rewritten
- [ ] All tasks in the phase file are done (or explicitly deferred in STATUS.md with reason)
- [ ] All required tests for this phase exist and pass
  - `pytest`: <paste summary line>
  - `pytest --docker`: <paste summary line>
- [ ] `ruff check .` and `ruff format --check .` clean
- [ ] Specs updated if behaviour changed (DATA-CONTRACTS / CLI-SPEC / DETECTION-RULES / SANDBOX-SPEC); ADR added if architectural
- [ ] No safety rule weakened (SAFETY-POLICY.md); sandbox flags unchanged or ADR attached
- [ ] No verdict path can report an incomplete run as clean
- [ ] STATUS.md, WORKLOG.md and CHANGELOG.md updated

**Merge method: "Create a merge commit" only (no squash / rebase). Merged by the owner.**

## Owner verification

<!-- Paste the output of the "Reviewer verification" commands from the phase file. -->

## Deviations from spec / open issues

<!-- Anything not as specified, and why. -->
