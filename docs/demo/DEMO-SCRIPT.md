# In-Class Demo Script

Target length: **7–8 minutes** live, plus questions. Automated by `scripts/demo.ps1` (Phase 8);
this document is the human script. The presentation slides are out of scope here, but slide 1–2
should set up the problem before step 1.

## 0. Pre-flight (do this 15 minutes before your slot)

```powershell
cd "<repo path>"
.\.venv\Scripts\Activate.ps1
# Docker Desktop: start it, wait until "Engine running"
.\scripts\demo.ps1 -Preflight      # runs doctor + one warm-up scan
```

Checklist:
- [ ] `packagescope doctor` → all PASS (image, network, strace, tarballs, advisories)
- [ ] Laptop on charger; notifications off; display scaling readable; terminal font ≥ 16 pt
- [ ] Browser ready for HTML reports; VS Code open on the repo (to show package source diffs)
- [ ] `docs/demo/fallback/` present (in case Docker misbehaves)
- [ ] Wi-Fi not needed (everything is offline after prep)

## 1. The problem (30 s, talk)

"AI assistants suggest packages; people install them without checking. Two risks: known
vulnerabilities, and packages that *do* something unexpected — at install time, or only when you
use them. PackageScope combines recorded npm audit warnings with behaviour observed in an offline
sandbox, compares versions, and never says 'safe'."

## 2. Show the two package versions (45 s)

In VS Code, show `targets/controlled/datefmt-demo/1.0.0/index.js` vs `1.1.0/package.json`
(`postinstall`) and `1.1.0/lib/telemetry.js`. Point out: the API still formats dates correctly; the
update reads a fake credentials file, runs `uname`, tries an external IP, and posts to a local server.
Mention the safety guard and the fake per-run canary.

## 3. Main demo — C1: benign → install-time payload (2 min)

```powershell
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.1.0
```
Talk over the console summary, then open `comparison.html`:
- headline: new install-time actions, high-severity findings;
- **added actions** with phase = install;
- open finding "Sensitive file access" → evidence: exact strace line (`openat(... "/home/sandbox/.aws/credentials" ...)`), process `node lib/setup.js`, time `+2.5458 s` in the committed S2 example;
- **attempts vs delivery**: `203.0.113.10:80` attempted but blocked; `collector:8080` delivered, **canary delivered = yes**.

## 4. C2: install looks clean, use is not (1.5 min)

```powershell
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.2.0
```
- install phase: **no new findings** ("if you only reviewed installation, you'd accept this");
- use phase: the same actions appear when `format()` is first called;
- optional: `packagescope compare datefmt-demo@1.1.0 datefmt-demo@1.2.0` → "actions moved from installation to use".

## 5. Incomplete test is never clean (45 s)

```powershell
packagescope scan datefmt-demo@1.3.0 --use-timeout 10
```
Open report: amber **INCONCLUSIVE** banner, reason "use phase timed out", text "absence of
findings means nothing". Exit code 3.

## 6. Known warnings (45 s)

```powershell
packagescope scan lodash@4.17.20
packagescope advisory datefmt-demo@1.1.0
```
- lodash: behaviour **no rule violations observed**, but advisories listed (counts from the recorded
  npm audit, with recorded date) — "behaviour and known vulnerabilities are different questions";
- datefmt-demo: advisory check **UNAVAILABLE** — not published — stated explicitly.

## 7. Evaluation results (45 s)

Open `evaluation/results/final/summary.md`: detection rate, false alarms, incomplete handling,
consistency over 5 runs, timing table.

## 8. Limitations (30 s, talk)

Only exercised functions; time-bombs/sandbox detection can evade; dependency-free packages only;
a clean result means "no rule violation observed in this completed test".

## Fallback plan

| Problem | Action |
|---|---|
| Docker Desktop won't start / engine error | `.\scripts\demo.ps1 -Fallback` — opens pre-generated reports from `docs/demo/fallback/`; explain they were produced by the same commands (show `manifest.json`) |
| A scan hangs | Ctrl+C; run `packagescope env down`; show fallback for that step |
| Projector resolution issue | Use Markdown reports in VS Code preview |
| Evaluator asks for another package | Explain catalog + offline + dependency-free constraint; show USAGE.md "Adding a package" |

Keep a screen recording of a full successful demo on the desktop as a last resort.
