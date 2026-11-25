# Glossary

| Term | Meaning in this project |
|---|---|
| **Advisory** | A published vulnerability record (e.g. GHSA) reported by `npm audit` for a package version |
| **Advisory status** | `available` (recorded audit data summarized) or `unavailable` with a reason (`not_published`, `not_recorded`, `npm_error`, `malformed`) |
| **Canary** | A random fake secret generated per run and planted in fake credential files; seeing it at the collector proves read + delivery |
| **Catalog** | `targets/catalog.json`: the list of packages/versions PackageScope can analyse, with tarball, usage script and advisory paths |
| **Collector** | The local HTTP test server container (alias `collector`, port 8080) that records requests from the sandbox |
| **Completeness** | `complete`, `incomplete` or `partial` — whether the test fully ran (DETECTION-RULES §5) |
| **Controlled package** | A test package written in this repo (`datefmt-demo`) with known, guarded behaviour; never published |
| **Delivery (confirmed)** | The collector actually received data (PS-R4), as opposed to a network attempt (PS-R2) |
| **Evidence** | The exact trace line(s) (file + line number + raw text) or collector log line supporting a finding |
| **Event** | One classified syscall (file / process / network) with process attribution and evidence |
| **Finding** | A rule hit, deduplicated by (rule, phase, target), with severity and evidence |
| **Ground truth** | Expected findings/verdicts per scenario, written from package source before evaluation |
| **Install phase** | `npm install` of the package tarball in the sandbox, including lifecycle scripts |
| **Lifecycle script** | `preinstall`/`install`/`postinstall` scripts in `package.json` that npm runs on install |
| **Noise prefix** | Path prefix in the policy whose file accesses are normal runtime activity and not "notable" |
| **Observed action** | Deduplicated, normalized action per phase (signature), used for comparison |
| **Phase** | `install` or `use` (plus `unknown` for collector requests outside both windows) |
| **Policy** | `default_policy.toml`: sensitive paths, program allowlists, endpoint labels, noise prefixes |
| **Run / run dir** | One sandbox execution of one package version, stored in `runs/<run_id>/` |
| **Sandbox** | The disposable, hardened, offline Docker container that runs the package under strace |
| **Scenario** | A named evaluation case (S1–S4b, R1–R4, C1–C4) |
| **Signature** | `<category>:<action>:<target>`, phase-independent identity of an observed action |
| **strace** | Linux tool that records system calls made by a process and its children |
| **Usage script** | Short script that exercises a package's API in the use phase (`targets/usage/`) |
| **Use phase** | Running the usage script with the installed package |
| **Verdict** | `REVIEW_REQUIRED`, `NO_VIOLATIONS_OBSERVED` or `INCONCLUSIVE` — never "safe" |
