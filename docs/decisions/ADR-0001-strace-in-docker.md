# ADR-0001: Behaviour monitoring with strace inside a Linux container

- **Status:** Accepted — Phase 1 must append the verification result below
- **Date:** 2026-11-25
- **Phase:** 1

## Context

The proposal requires recording file access, launched programs and network attempts during
installation and use, on a Windows development machine with Docker Desktop + WSL2, using an
existing monitoring tool.

## Decision

Run `strace -f -ttt -s 256 -yy -e trace=<selected syscalls>` inside a disposable
`node:22-bookworm-slim`-based container, once for the install phase (`npm install`) and once for
the use phase (`node usage.js`). Exact options and syscall list: SANDBOX-SPEC §4–5.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| strace (chosen) | Named in proposal; no kernel setup; per-process; easy to explain | ptrace overhead; text parsing; may need `SYS_PTRACE` |
| eBPF (bpftrace, Tracee) | Low overhead, rich | Kernel headers/privileges in WSL2; steep learning; too much for 4 days |
| Falco / auditd | Production-grade | Heavy setup, privileged, overkill |
| Node.js-level hooks (`--require` monkey-patching) | Easy | Bypassable by native code/child processes; not OS-level evidence |

## Consequences

- Parser must handle strace's text format (unfinished/resumed lines, signals, exits).
- A malicious package could detect ptrace; documented as a limitation.
- Docker Desktop may require `--cap-add SYS_PTRACE` (fallback order in SANDBOX-SPEC §3).

## Verification log (Phase 1, 2026-11-25)

Host: Windows 10 19045, Docker Desktop 29.5.3 (WSL2, kernel 6.18.58.1-microsoft-standard-WSL2,
cgroup v2, builtin seccomp profile).

| Item | Result |
|---|---|
| Base image digest | `node:22-bookworm-slim` = `node@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb` (tag resolved 2026-11-25) |
| Versions in image | node v22.23.5, npm 10.9.9, strace 6.1 |
| Works with `--cap-drop ALL` only? | **Yes.** `strace -f` runs with `--cap-drop ALL --security-opt no-new-privileges` and the default seccomp profile. Neither fallback (`--cap-add SYS_PTRACE`, `seccomp=unconfined`) is used; `STRACE_FALLBACK_ARGS` in `sandbox/runner.py` is empty and T-P1-04/T-P1-08 assert no `--cap-add` |
| Benign baseline (1.0.0) install: trace lines / duration | 1,992 lines, 9.32 s install phase (fixture `tests/fixtures/traces/datefmt-demo-1.0.0.install.trace`); 1.1.0: 2,090 lines, 6.23 s |
| Any AF_INET connects in benign install? | **None** (0 `connect(... AF_INET...)` lines; e2e test `test_benign_baseline_install_has_no_inet_connects`). 1.1.0 install shows exactly 3: `203.0.113.10:80` (ENETUNREACH), DNS `127.0.0.11:53`, collector `:8080` |

### Amendment: `--seccomp-bpf` and container-local trace file

The first harness wrote the trace straight to the `/out` bind mount and the 1.0.0 install took
17.6 s. Measured in the sandbox (same flags, cold Node compile cache each time, datefmt-demo
1.1.0 install):

| strace mode | trace written to | install time | execve | openat | credentials open | AF_INET connects |
|---|---|---|---|---|---|---|
| plain | `/out` (bind mount) | 11.92 s | 15 | 1997 | 1 | 3 |
| `--seccomp-bpf` | `/out` (bind mount) | 7.64 s | 15 | 1998 | 1 | 3 |
| plain | `/tmp` (container) | 6.96 s | 15 | 1998 | 1 | 3 |
| `--seccomp-bpf` | `/tmp` (container) | 2.91 s | 15 | 1999 | 1 | 3 |
| untraced | - | 1.39 s | - | - | - | - |

Decision: use `--seccomp-bpf` (identical events for the selected syscalls; it only avoids
stopping on syscalls we do not trace) and write the trace to `/tmp/packagescope-trace/` inside
the container, copying it to `/out` when the phase ends (SANDBOX-SPEC section 4). The harness's
own `timeout` always fires before the host watchdog, so the copy also happens for hanging
packages. Isolation flags are unchanged.

Known limitation (unchanged by this decision): strace and the package run as the same UID, so a
package that knows it is being traced could tamper with the trace file wherever it is written
(`/tmp` or `/out`). This is listed in the threat model; the canary delivery check (PS-R4) does
not depend on the trace.
