# PackageScope: beginner-friendly live presentation

Plan for **10–15 minutes** including the live commands. This is a speaking guide: the quoted
paragraphs can be said aloud, while the **Show** lines tell you what to put on screen. Speak
slowly enough for someone who has never used npm, Docker or a command line. Do not read file
paths, hashes or every row of a report aloud.

The project is a command-line tool. Its terminal summary and generated HTML reports are the
interface you demonstrate; it does not have a web dashboard. `scripts/demo.ps1` runs the
scenarios one at a time, opens the reports and pauses for Enter between sections.

## Before the audience arrives (about 15 minutes before)

1. Open PowerShell in the repository folder. Start Docker if its **engine** is unavailable; an
   open Docker Desktop window is not required when `packagescope doctor` passes.
2. Run the following **before** your slot, not while the audience waits:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   .\scripts\demo.ps1 -Preflight
   ```

3. Expect ten `[PASS]` lines, a completed scan of `datefmt-demo@1.0.0`, and
   `Preflight complete. The sandbox image is warm.` The scan's no-findings verdict only describes
   that completed run. If a check fails, use the fallback below.
4. Open this guide and `docs/security/SECURITY-ANALYSIS.md` in VS Code. Increase the PowerShell
   font size, put the browser beside it, silence notifications and connect the laptop charger.
   The demo reports are standalone HTML; internet is not needed after preparation.

## 1. The problem (about 1½ minutes)

**Show:** The title “PackageScope” on the README or the first line of this guide.

**Say:**

> “A software project is often assembled from packages written by other people. In JavaScript,
> developers commonly download these packages using npm. A package can be useful and still
> contain a known vulnerability, or it may start doing something unexpected after an update.
> Sometimes that extra behaviour runs immediately during installation. Sometimes it waits until
> the program calls a function. If we only look at the package name or check that our program
> still works, we can miss that change.”

> “The practical question is: before I accept a new package or update, what evidence can I
> collect about what it does?”

**Explain the two risks in simple terms:** A *known advisory* is a published warning about a
vulnerability. An *unexpected action* could be reading a credential file, starting another
program or trying to contact a network address. One kind of evidence does not replace the other.

## 2. What already exists, and what PackageScope adds (about 1½ minutes)

**Show:** The “How it works” diagram in `README.md`, or the system-context diagram in
`docs/architecture/ARCHITECTURE.md`.

**Say:**

> “npm audit already reports known warnings. Docker already gives us a separate place to run a
> package. A Linux tool called strace already records system calls, such as opening a file or
> connecting to a network address. PackageScope combines these pieces into one repeatable check.
> It prepares a package, runs its install step and a small usage example inside an isolated
> Docker environment, records what happened, compares versions and writes a report with the
> evidence behind each finding.”

> “The tool does not decide whether to trust a package for me. It gives me concrete observations
> to review and clearly says when a test did not finish.”

**If asked where the frontend is:** Point to the terminal summary, then an HTML report. The
command line starts the analysis; the HTML report presents its findings. There is no separate
server or account to set up.

## 3. The example package (about 1 minute)

**Show:** `targets/controlled/datefmt-demo/1.0.0/index.js`, then
`targets/controlled/datefmt-demo/1.1.0/package.json` and
`targets/controlled/datefmt-demo/1.1.0/lib/telemetry.js` in VS Code. Highlight
`postinstall` in `package.json`; do not read all the source.

**Say:**

> “For a clear demonstration I made controlled versions of a tiny date-formatting package.
> Version 1.0.0 simply formats dates. Version 1.1.0 still appears to do that job, but adds a
> post-install script. That script is code npm runs when the package is installed. In this test,
> it reads a fake credentials file, runs a system command and makes network attempts. The
> credentials are generated for the test; no real account or secret is used.”

> “This lets us know in advance which behaviour should be found and check whether the report
> actually shows it.”

## 4. First live example: an update changes installation behaviour (about 2 minutes)

**Action:** In PowerShell run `.\scripts\demo.ps1`. It first asks you to show the source.
Press Enter once you have explained the example package. The script runs this comparison:

```powershell
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.1.0
```

Wait for it to finish; do not launch another scan at the same time. It opens
`comparison.html` automatically. A review-required exit code is **expected** here.

**Say while the command runs:**

> “The first version is our baseline. PackageScope tests the old and new versions separately,
> then asks which actions appeared in the update. Both tests run inside the sandbox, not on my
> Windows computer.”

**Show in the report:** The headline, added actions and install-phase findings. Open the
“Sensitive file access” evidence if time permits.

**Say:**

> “The result is REVIEW_REQUIRED. That means the tool observed actions worth investigating.
> The report says *when* they happened—during installation—and shows the exact recorded trace
> line for the fake credential-file read. It also separates an attempted outside connection,
> which the sandbox blocked, from delivery to its local test collector. The collector received
> the fake marker, so this report can distinguish an attempted send from a confirmed local
> delivery.”

**Plain-language translation:** `strace` is a record of requests a program made to the
operating system. The expandable evidence lets a reviewer check that a finding is grounded in
an observed action rather than just a label.

## 5. Second example: the change waits until use (about 1½ minutes)

**Action:** Return to PowerShell and press Enter. The script compares 1.0.0 with 1.2.0:

```powershell
packagescope compare datefmt-demo@1.0.0 datefmt-demo@1.2.0
```

**Show:** The new findings grouped under **use**, with no new install-phase findings.

**Say:**

> “This version demonstrates a different hiding place. Its installation does not introduce
> these findings. The actions appear when the usage script calls the package's formatting
> function. If we watched only installation, we would miss this example. PackageScope records
> both phases, and the comparison tells us where the change happened.”

The usage script exercises selected functions; it cannot cover every possible path through a
real package.

## 6. A test that does not finish (about 1 minute)

**Action:** Press Enter. The script runs:

```powershell
packagescope scan datefmt-demo@1.3.0 --use-timeout 10
```

**Show:** `INCONCLUSIVE`, the timeout reason and the incomplete use phase.

**Say:**

> “Here the use step reaches its time limit. There may be zero findings, but we did not finish
> watching the package. Reporting that as a clean result would be misleading. PackageScope
> instead says INCONCLUSIVE and explains why. The command's exit code 3 is expected for this
> demonstration.”

## 7. Known warnings are a separate question (about 1 minute)

**Action:** Press Enter. The script scans `lodash@4.17.20`, then looks up an advisory for the
controlled package. It opens the lodash HTML report.

**Show:** Its behavioural verdict and the recorded advisory section.

**Say:**

> “In this short exercised run, no behavioural rule fired for lodash. The recorded npm audit
> snapshot still contains a known warning. This is why the report keeps advisories separate from
> observed behaviour: one test cannot cancel the other. The controlled date-formatting package
> is not published to npm, so its advisory status is UNAVAILABLE, which the tool states plainly.”

The warning is from a **recorded snapshot**, not a live registry query during the demo.

## 8. Results and limitations (about 2 minutes)

**Action:** Press Enter to open `evaluation/results/final/summary.md`. Show the summary, then
point to `docs/security/SECURITY-ANALYSIS.md` for the detailed discussion.

**Say:**

> “I evaluated controlled examples, real-package examples and version comparisons, repeating
> each scenario five times. In the two controlled suspicious scenarios, all seven expected
> findings appeared in every repeat. The benign scenarios produced zero behavioural false
> alarms in this evaluation. Every deliberately incomplete run—ten out of ten—was marked
> inconclusive. These are results for this selected test set, not a promise about every npm
> package.”

> “The biggest lesson is that checking only known warnings, or only installation, leaves gaps.
> Another lesson is that an unfinished test must be visibly unfinished. PackageScope is limited
> by the functions its usage script calls; behaviour triggered by different inputs, long delays
> or detection of the sandbox may be missed. It currently supports selected, prepared,
> dependency-free packages.”

**Close with:** “PackageScope helps a developer make a better-informed review decision by
showing known warnings, observed actions, version changes and the evidence and limits of each
run.”

## 9. Where the required deliverables are (about 30 seconds)

If the teacher asks what is being submitted, show these paths rather than opening every file:

| Deliverable | Location |
|---|---|
| Source code | `src/packagescope/`, `sandbox/`, `targets/`, `tests/` |
| Run instructions | `README.md`, `docs/guides/SETUP.md`, `docs/guides/USAGE.md` |
| Architecture | `docs/architecture/ARCHITECTURE.md` and its linked specifications |
| Security analysis | `docs/security/SECURITY-ANALYSIS.md`; measured evidence in `evaluation/results/final/` |

## Quick help during questions

- **What is npm?** A tool that downloads JavaScript packages for a project.
- **What is an advisory?** A published warning about a known vulnerability.
- **What is a sandbox?** A restricted environment for observing the package without giving it
  normal access to the host computer or the internet.
- **What is strace?** A Linux tool that records operating-system actions requested by a process.
- **Why compare versions?** A package can keep working while a new version adds unwanted actions.
- **What do the verdicts mean?** `REVIEW_REQUIRED`: observed findings need investigation.
  `INCONCLUSIVE`: the test did not complete. `NO_VIOLATIONS_OBSERVED`: no rule fired in a
  completed, limited test; it is not a general guarantee.
- **Why are there fake credentials?** They let us test and confirm a sensitive-file read and
  local delivery without exposing real secrets.

## If the live demo has a problem

| Situation | What to do and say |
|---|---|
| Docker engine unavailable | Run `.\scripts\demo.ps1 -Fallback`. “These are saved HTML, Markdown and JSON reports from the accepted evaluation; the evidence and manifests are included.” |
| A scan stalls | Stop it with Ctrl+C. Do not start a second scan alongside it. Use the fallback reports for that step. |
| Browser is hard to read on the projector | Open the corresponding `report.md` or `comparison.md` in VS Code, or zoom the browser. |
| Running short of time | Demonstrate C1 and the incomplete-run report, then summarize C2, advisories and evaluation results verbally. |

The fallback files are under `docs/demo/fallback/`. For deeper technical questions, use
`docs/demo/VIVA-QA.md`. Do not claim that a finding-free run proves anything about behaviour
outside the tested package version and exercised functions.
