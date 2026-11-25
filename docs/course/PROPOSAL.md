# Project Proposal (verbatim transcript)

> Source: [`project-proposal.pdf`](project-proposal.pdf). This is a faithful text transcript so that
> agents and tools can read it without parsing the PDF. **Do not edit.** If the PDF and this file
> ever disagree, the PDF wins. Interpretation of this proposal lives in
> [`../product/PRD.md`](../product/PRD.md) and [`../product/SCOPE.md`](../product/SCOPE.md).

---

## PackageScope

**Uncovering Hidden Risks in npm Dependencies**
CS3002 Information Security
Name: Irtaza Shahzad | Roll No: 23L-0959 | Section: BCS-7K

### Problem and importance

Large language models (LLMs) and AI coding agents can help users write code and install software
packages. A user may accept a suggested package or let an agent install it without checking its
source, version or security history. npm packages are reusable software components commonly used
in JavaScript applications. An AI recommendation alone does not establish that a package is safe.

This creates two risks: a package may contain a reported security vulnerability, or it may perform
unexpected actions when executed. For example, a compromised date-formatting package could still
format dates correctly while reading private files or trying to send information elsewhere. Harmful
code may run during installation or only when the application uses the package, as documented in
the Jscrambler attack [1].

### Proposed solution

I propose PackageScope, a small security tool that helps developers review packages suggested by AI
tools or chosen manually. It will bring together known vulnerability warnings from npm audit [2] and
observations from running a package in a controlled environment. It will also compare two versions
to highlight changes that deserve attention.

For example, its report could show that an update accessed a fake credentials file during
installation, while the earlier version did not. The reviewer will see what happened, when it
happened and the supporting evidence. PackageScope will support a decision to investigate or reject
an update; it will not automatically certify packages as safe.

### Project objectives

- **Review known warnings.** Summarize an existing npm audit report and clearly state when that
  check is unavailable.
- **Observe package behavior.** Record relevant file access, launched programs and network attempts
  during installation and use.
- **Compare versions.** Highlight newly observed actions and changes in when those actions occur.
- **Explain the findings.** Apply simple security rules, show evidence and identify incomplete
  tests. A failed test must never appear as a clean result.

### How the prototype will work

Development will use Windows with Docker Desktop and WSL2. Known vulnerability warnings will come
from npm audit during preparation. Each version will then be installed and tested inside an
isolated Linux container. strace, an existing monitoring tool, will record selected
operating-system actions. Python will organize these records, apply the security rules and compare
versions. Logging and rule checks will work without an LLM. Each selected package will have a short
usage script.

### Scope and safety

The core prototype will support three to five selected JavaScript packages on Linux and four
controlled test scenarios. It will provide a command-line interface and a readable report. Each
package will have a prepared usage script. The project will use existing monitoring and advisory
tools, with a small set of rules for sensitive-file access, network attempts and permitted programs.

Package execution will use fake secrets and a local test server, with external internet access
blocked. Advisory checks will occur separately during preparation. Tests will have time and
resource limits and no access to personal host files or real credentials. Package versions and test
inputs will be recorded for repeatability. Automatic package discovery, live malware, automatic
fixes, other ecosystems and a web dashboard are outside the core scope.

### Demonstration and evaluation

The main demonstration will compare an ordinary test package with an updated version that reads a
fake credentials file and sends a test value to the local server. Another example will perform the
same action only when the package is used. These scenarios will show why reviewing installation
alone can miss relevant behavior.

Evaluation will cover permitted activity, suspicious activity during installation, suspicious
activity during use, and an incomplete run. I will measure detection of the introduced actions,
false alarms, analysis time and consistency across repeated tests. The vulnerability-report summary
will be checked against the original npm audit output. Network attempts and delivery confirmed by
the local server will be reported separately.

The results will be limited to the selected packages and exercised functions. A vulnerability may
not produce visible suspicious behavior, and harmful code may wait or require different inputs.
PackageScope will therefore complement existing security checks and human review. An uneventful run
will mean only that no rule violation was observed in that completed test.

### Development approach

I will first build the isolated test environment and detect one known file-access action. Next, I
will add monitoring during package use, version comparison and simple security rules. I will then
incorporate the existing vulnerability report, test the selected examples and complete the
documentation. A reliable core will take priority over interface styling or additional package
support.

### Expected outcome and deliverables

The outcome will be a working prototype that helps developers make more informed decisions about
packages, including those introduced through AI-assisted development. Deliverables will include
source code, controlled test packages, readable and machine-readable reports, setup instructions,
architecture documentation, and a security analysis explaining findings, performance and
limitations.

### References

1. Socket Research Team. *Jscrambler npm Package Compromised in Supply Chain Attack.*
   <https://socket.dev/blog/jscrambler-supply-chain-attack>
2. npm Documentation. *npm audit.* <https://docs.npmjs.com/cli/npm-audit/>
