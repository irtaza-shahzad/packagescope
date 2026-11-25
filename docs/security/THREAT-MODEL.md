# Threat Model

Two views: (A) the threat PackageScope helps detect, and (B) threats against PackageScope itself
(it deliberately runs untrusted code). Method: assets → adversaries → attack paths → controls →
residual risk (STRIDE-style categories noted).

## A. Problem domain: npm supply-chain threats

### A.1 Assets (of a developer adopting a package)
Credentials on the developer machine/CI (`~/.aws`, `~/.ssh`, `.npmrc` tokens, `.env`), source
code, build integrity, network position.

### A.2 Adversaries
| Adversary | Capability | Example |
|---|---|---|
| Account takeover of a maintainer | Publishes a malicious **update** of a popular package | Jscrambler compromise (proposal ref. 1), event-stream, ua-parser-js |
| Typosquatter / slopsquatter | Publishes a look-alike package that LLMs may hallucinate or suggest | `reqeusts`-style names; AI-suggested non-existent packages |
| Protestware / insider | Adds conditional destructive or exfiltration logic | node-ipc |

### A.3 Attack techniques and PackageScope coverage

| Technique | When | Detected by | Coverage |
|---|---|---|---|
| Lifecycle script (`preinstall`/`postinstall`) reads credentials and exfiltrates | Install | PS-R1, PS-R2, PS-R4, PS-R5 | Yes (S2) |
| Payload runs when a function is called | Use | Same rules, use phase | Yes, **only for exercised functions** (S3) |
| Spawns shell/recon tools | Install/use | PS-R3 | Yes |
| Contacts remote host by IP or name | Install/use | PS-R2 (attempt); no delivery possible offline | Yes (attempt) |
| Known-vulnerable version (not malicious) | n/a | Advisory summary | Yes, if published and recorded |
| Delayed/time-bomb or environment-conditional payload (e.g. only on CI, only after date X) | Later | — | **No** (limitation) |
| Sandbox/ptrace detection and evasion | Any | — | **No** (limitation) |
| Malicious transitive dependency | Install | — | **Out of scope** (dependency-free targets only) |
| Obfuscated in-memory behaviour without syscalls of interest | Any | — | **No** |
| Writes persistence (e.g. modifies `~/.bashrc`) | Install/use | Notable file events (Should) | Partial (observed action, no rule) |

## B. Threats to PackageScope itself

### B.1 Assets
Host files and credentials of the owner; integrity of reports (a report must not lie); the host OS;
Docker Desktop VM.

### B.2 Trust boundaries
See ARCHITECTURE §7: host (trusted) ↔ sandbox container (untrusted code) ↔ collector
(our code, untrusted input). All data returning to the host is untrusted.

### B.3 Threats and controls

| # | STRIDE | Threat | Control | Residual risk |
|---|---|---|---|---|
| T1 | Elevation | Container escape from the sandbox | Non-root, `--cap-drop ALL`, `no-new-privileges`, default seccomp (unless fallback), no privileged mode, no docker.sock, current Docker Desktop | Kernel/Docker 0-day; accepted for controlled targets |
| T2 | Info disclosure | Package reads host files or real credentials | Only per-run copies mounted; fake canary secrets; no home mount | Low |
| T3 | Info disclosure | Package exfiltrates to the internet | `--internal` network; collector only | Low |
| T4 | DoS | Fork bomb / memory / disk fill / infinite loop | `--pids-limit`, `--memory`, `--cpus`, `ulimit -f`, phase timeouts, host watchdog | Low |
| T5 | Tampering | Package tampers with its own trace or outputs in `/out` (e.g. truncates `install.trace`, writes fake `*.exit`) | Detect missing/empty/unparseable traces → INCOMPLETE; *(note)* package code runs as the same user that owns `/out` and the in-container trace directory `/tmp/packagescope-trace` (ADR-0001 amendment) — a malicious package **could** overwrite trace files | **Medium — documented limitation.** Mitigation idea (future): run strace as a different user or stream traces to a second container |
| T6 | Tampering / Spoofing | Malicious output injects HTML/JS into reports (XSS) or breaks Markdown | Jinja2 autoescape, no JS, code-span escaping (FR-RPT-11, T-P6-08/09) | Low |
| T7 | DoS | Huge or pathological trace lines crash/slow the parser | `-s 256`, size limits, tolerant parser, unparsed counting, perf test | Low |
| T8 | Repudiation | Results cannot be reproduced or attributed | Manifest with hashes, image ID, versions, policy hash; evaluation results committed | Low |
| T9 | Tampering | Vendored tarball swapped | SHA-256 lock check before every scan | Low |
| T10 | Elevation | Host-side prep runs package scripts | Only `npm pack --ignore-scripts`, lockfile-only install with `--ignore-scripts`, `npm audit`; deterministic Python builder for controlled packages | Low |
| T11 | Spoofing | Package detects the sandbox and behaves benignly (false negative) | None (out of scope) — reported honestly via coverage + disclaimer | Accepted |
| T12 | Info disclosure | Canary values in committed results | Canaries are random fake strings, not real credential material | None |

### B.4 Security requirements derived
NFR-SAFE-01..05, NFR-SEC-01..03, FR-SBX-02..05, FR-RPT-11 (see REQUIREMENTS.md).
