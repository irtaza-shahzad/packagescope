# Risk Register

Likelihood/Impact: L(ow) / M(edium) / H(igh). Agents: when a risk materializes, note it in
`STATUS.md` → Blockers and update the "Status" column here.

| ID | Risk | L | I | Mitigation / contingency | Owner phase | Status |
|---|---|---|---|---|---|---|
| R-01 | strace fails inside Docker Desktop container (`ptrace: Operation not permitted`) | M | H | Verify first thing in Phase 1. Fallback order: `--cap-add SYS_PTRACE` → `--security-opt seccomp=unconfined` (sandbox only, pre-approved by owner D5, documented in ADR-0001 and security analysis) | 1 | Closed (Phase 1): strace works with `--cap-drop ALL` + `no-new-privileges`; no fallback used (ADR-0001 log) |
| R-02 | npm contacts the network during offline install (update notifier, audit, fund, registry metadata) → false PS-R2 on benign packages | M | H | ENV in Dockerfile + `--offline --no-audit --no-fund`; check benign baseline has zero AF_INET connects; fix config, never filter in rules | 1, 3 | Verified (Phase 1): benign 1.0.0 install has 0 AF_INET connects (e2e test); re-check in Phase 3 use phase |
| R-03 | strace output edge cases break the parser (resumed lines, escapes, truncated last line, `-yy` annotations) | H | M | Build parser against **real** fixtures captured in Phase 1; tolerant parsing; unparsed counter with threshold 1% → incomplete | 2 | Open |
| R-04 | CRLF line endings in `harness.sh` break the container | H | M | `.gitattributes` (`*.sh text eol=lf`); Dockerfile `sed -i 's/\r$//'`; test `harness.sh` contains no `\r` | 0, 1 | Mitigated by design |
| R-05 | Paths with spaces (`Semester 7`) break docker mounts or subprocess calls | M | M | List-form subprocess; absolute resolved paths; integration tests run from the owner's real path | 1 | Mitigated (Phase 1): all Docker tests run from the owner's path with spaces; unit fixtures use a temp repo path with spaces |
| R-06 | Docker Desktop not running / WSL issue on demo day | M | H | `packagescope doctor`; demo pre-flight checklist; fallback outputs in `docs/demo/fallback/`; screen recording | 8 | Open |
| R-07 | Non-deterministic results (DNS timing, IPs, temp names) break consistency metric | M | M | Normalization (collector IP, DNS label, run tokens); signatures exclude PIDs/timestamps; investigate any inconsistency before adjusting | 2, 7 | Open |
| R-08 | Advisory data changes or `npm audit` errors (ENOLOCK, registry outage) | M | L | Record once in prep and commit; summarizer handles error JSON as `UNAVAILABLE(npm_error)` | 5 | Open |
| R-09 | Agents drift from specs or expand scope | M | H | AGENTS.md rules; phase gates; owner review per phase; PR template checklist | all | Open |
| R-10 | Time overrun | M | H | Checkpoints + cut list (ROADMAP §5); parallel P5a | all | Open |
| R-11 | Use-phase `node` keeps running (pending timers/sockets) in benign packages → spurious timeouts | L | M | Payload/request timeouts; usage scripts exit explicitly (`process.exitCode`); 30 s limit | 3 | Open |
| R-12 | Collector READY race (sandbox starts before collector listens) → missing delivery | M | M | Poll `docker logs` for READY before starting sandbox; mark `collector_unavailable` otherwise | 1 | Mitigated (Phase 1): runner waits for READY (max 10 s); `network.collector_ready` recorded in manifest |
| R-13 | Clock skew between collector and sandbox timestamps → wrong phase for PS-R4 | L | L | Both run in the same Docker Desktop VM; fall back to phase `unknown`, never drop the finding | 3 | Open |
| R-14 | Large traces slow down bind-mounted I/O on Windows | L | M | Selected syscalls only, `-s 256`; measure in Phase 1 | 1 | Open |
| R-15 | XSS or Markdown injection in reports from untrusted package output | M | M | Jinja2 autoescape; Markdown code spans with backtick neutralization; tests with `<script>` payloads | 6 | Open |
| R-16 | Accidental execution of a controlled payload on the host | L | H | Payload guard; never `npm install` targets on host; tarball builder doesn't run scripts; README warnings | 1 | Mitigated by design |
| R-17 | Project folder is nested inside the parent "Information Security" git repo | H | L | Separate repo initialized in `Project/` (remote `irtaza-shahzad/packagescope`); parent repo ignores and no longer tracks `Project/` (commit `1b29d99` there) | 0 | Mitigated |
| R-19 | Two scans share `packagescope-net` at once (parallel `pytest --docker` sessions, a second terminal, leftovers) → `collector` resolves to two collectors; the payload may deliver to the other run's collector, so PS-R4 evidence and the `collector:8080` label are lost | M | M | Runner refuses to start while another container is on the network and re-checks after its collector starts (SANDBOX-SPEC §7 steps 4–5); scans run one at a time | 4 | Mitigated (Phase 4): seen once when two Level C sessions overlapped; guard + T-P4-12 |
| R-18 | Evaluator asks to scan an arbitrary package live | M | M | Explain scope (catalog-based, offline, dependency-free); show how to add a catalog entry (USAGE.md); optional rehearsal adding one dependency-free package | 8 | Open |
