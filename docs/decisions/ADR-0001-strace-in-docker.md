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

## Verification log (Phase 1 fills this in)

| Item | Result |
|---|---|
| Base image digest | _tbd_ |
| strace version in image | _tbd_ |
| Works with `--cap-drop ALL` only? | _tbd_ (if no: error text + chosen fallback) |
| Benign baseline (1.0.0) install: trace lines / duration | _tbd_ |
| Any AF_INET connects in benign install? | _tbd_ (must be none; else root cause + fix) |
