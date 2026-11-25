# Viva / Evaluation Q&A Preparation

Likely questions from the teacher/TA with short, defensible answers. The owner should rewrite
these in their own words before the evaluation and update any answer that changed during the build.

## Concept

**Q: Why not just use `npm audit`?**
A: `npm audit` only knows published vulnerabilities. A freshly compromised update (like
Jscrambler) has no advisory yet. PackageScope adds behavioural evidence and version comparison;
the advisory summary is still included because both questions matter.

**Q: Does "no rule violations observed" mean the package is safe?**
A: No. It means no rule fired during a completed test of the install lifecycle and the functions
the usage script exercised. That's why the tool never uses the word "safe" and incomplete runs are
INCONCLUSIVE.

**Q: Where does AI come in?**
A: The motivation: AI assistants suggest/install packages. PackageScope is a reviewer's check
on those suggestions. Analysis itself is deterministic and does not use an LLM (as proposed), so
results are explainable and reproducible.

## Technical

**Q: Why strace and not eBPF/Falco?**
A: strace is an existing, well-understood tool that works inside an unprivileged container on
Docker Desktop with no kernel setup — feasible in the time available. eBPF is lower overhead but
needs privileges/kernel support in WSL2. (ADR-0001)

**Q: How do you know data was actually sent, not just attempted?**
A: strace shows `connect()` attempts; the local collector logs what it actually received. The
canary is random per run and only exists in the fake credentials file, so seeing it at the
collector proves the file was read *and* its content delivered. Reported separately (PS-R2 vs PS-R4).

**Q: How is the internet blocked?**
A: The sandbox is only attached to a Docker `--internal` network. The only reachable host is the
per-run collector. Tested by trying `1.1.1.1` and `example.com` from inside (T-P1-02).

**Q: Could the malicious package escape the container or harm your laptop?**
A: Defense in depth: non-root, all capabilities dropped, no-new-privileges, resource limits,
timeouts, only copies of inputs mounted, no Docker socket, fake secrets. Container escape would need
a kernel/Docker vulnerability; the test packages are our own controlled code, not live malware.

**Q: Could a package fool PackageScope?**
A: Yes, and we say so: detect ptrace/sandbox, wait (time bomb), trigger only on specific inputs or
CI, or even overwrite its own trace file (same user — threat T5). Incomplete or tampered traces
are flagged; evasion is a stated limitation.

**Q: How do you compare versions when PIDs and timings change every run?**
A: Normalized action signatures (`category:action:target`) with collector IP and DNS resolver
labelled, compared by the set of phases where they occur — so "moved from install to use" is
detectable. (ADR-0007)

**Q: What counts as a false alarm and how many did you get?**
A: Any finding on a benign target (S1, lodash, minimist, incomplete scenarios). Number: _from
`evaluation/results/final/summary.md`_.

**Q: Why are the real packages only lodash and minimist?**
A: The sandbox is offline, so targets must install from a single tarball with no dependencies.
Supporting dependency trees needs an offline registry mirror — future work.

**Q: How long does a scan take?**
A: _Mean/median from the timing table._ Most time is Docker start-up and npm under strace.

## Evaluation

**Q: Isn't it circular to test with packages you wrote?**
A: Partly — the controlled packages demonstrate that the pipeline detects the behaviours described
in the proposal and handles incomplete runs honestly; real packages check false alarms. Ground
truth was written from source before running, and it was never edited to make results pass.

**Q: How did you verify the npm audit summary?**
A: Automated test and evaluation metric: summary counts must equal the raw report's
`metadata.vulnerabilities` exactly, and every advisory object appears once.

## Process

**Q: How did you make sure the prototype is reliable?**
A: Each phase was built against a written spec and had automated tests plus a gate I verified
manually (commands in the phase files). Every change went through a pull request with test
results, and design decisions are recorded as ADRs.
