# Phase 2 — strace Parsing and Event Model

| Field | Value |
|---|---|
| Milestone at exit | — (feeds M2) |
| Day / effort | D2 Thu morning, ~4 h |
| Branch | `phase/2-trace-parser` |
| Depends on | Phase 1 (real trace fixtures) |

## Goal

Turn raw strace text into attributed, normalized, evidence-carrying events (`events.jsonl`) that
the rules engine and comparison can rely on.

## Read before starting

`DATA-CONTRACTS.md` §3–4, `SANDBOX-SPEC.md` §5, `DETECTION-RULES.md` §2 (noise, endpoint labels)
and §7, ADR-0007, the real fixtures in `tests/fixtures/traces/`.

## Tasks

- [x] **P2.1 Models** in `models.py`: `SyscallRecord`, `ProcessInfo`, `Event`, `ParseStats`
  (dataclasses with `to_dict`/`from_dict`).
- [x] **P2.2 Line parser** `trace/parser.py`. Line shape with `-f -ttt -yy`:
  `<pid> <epoch> <syscall>(<args>) = <ret>[<annotation>] [<ERRNO> (<text>)]`. Handle:
  - normal complete lines;
  - `<pid> <ts> <syscall>(<partial args> <unfinished ...>` + later `<pid> <ts> <... <syscall> resumed><rest>) = <ret>` → merge into one record (evidence = start line);
  - `--- SIGxxx {...} ---` (ignored, counted);
  - `+++ exited with N +++` / `+++ killed by SIGxxx +++` (process end; counted);
  - quoted strings with C escapes (`\"`, `\\`, `\n`, `\x..`, octal) and truncation marker `"..."...`;
  - `-yy` fd annotations like `3</path>` and `5<TCP:[1.2.3.4:5->6.7.8.9:10]>`;
  - lines without pid prefix (first exec, if strace omits it) — treat as the root pid;
  - truncated/garbled last line → counted as `unparsed`, never raises.
- [x] **P2.3 Argument decoding** for the traced syscalls only: `execve`/`execveat` (path, argv
  array), `open`/`openat`/`openat2`/`creat` (path, flags), `connect`/`sendto`/`sendmsg` (sockaddr:
  `AF_INET` `sin_port=htons(N), sin_addr=inet_addr("x")`; `AF_INET6` `sin6_port`, `inet_pton(AF_INET6, "x", ...)`;
  `AF_UNIX`, `AF_NETLINK` recognised but non-network), `clone`/`clone3` (flags incl.
  `CLONE_THREAD`; child pid = return value), `fork`/`vfork`.
- [x] **P2.4 Process tree** `trace/process_tree.py`: root = first pid; on clone/fork return value
  create child (inherit exe/argv; `tgid` = parent tgid if `CLONE_THREAD` else child pid); on
  successful execve update exe/argv of that pid; a cwd is not tracked by the tree (relative
  paths are joined to the directory `-yy` prints for the dirfd, e.g.
  `AT_FDCWD</sandbox/project/node_modules/x>`; without that annotation they stay as-is; both
  cases mark `details.relative=true`).
- [x] **P2.5 Event builder** `trace/events.py`: classify (DATA-CONTRACTS §3 tables), set
  `success`/`retval`/`errno`, `t_rel_s` from the phase start (`phases.log` `*_start`; fallback =
  first trace timestamp), ids `<phase>-<6-digit seq>`.
- [x] **P2.6 Normalizer** `trace/normalize.py`: endpoint labels (policy + collector IP from
  manifest), IPv6 formatting, path normalization (collapse `//`, strip run-specific tokens such
  as the run_id), signature builder `<category>:<action>:<target>`.
- [x] **P2.7 Observed-action aggregation** `analysis/observed.py` (DETECTION-RULES §7), with the
  noise filter (Should; if cut, include only exec/network/sensitive).
- [x] **P2.8 Pipeline hook**: after a run, the runner writes `events.jsonl` and parse stats;
  `scan` prints counts (events per category per phase).
- [x] **P2.9** Docs/STATUS/WORKLOG/CHANGELOG.

## Required tests

| ID | Level | File | Asserts |
|---|---|---|---|
| T-P2-01 | unit | `tests/unit/test_parser.py` | Normal `openat` line → syscall, args, retval, pid, ts |
| T-P2-02 | unit | `test_parser.py` | Unfinished + resumed pair (interleaved with another pid's line) merges correctly; evidence points to start line |
| T-P2-03 | unit | `test_parser.py` | Signal and exit lines are ignored/counted, not unparsed |
| T-P2-04 | unit | `test_parser.py` | Truncated last line → unparsed count 1, no exception |
| T-P2-05 | unit | `test_parser.py` | Escaped strings (`\"`, `\\`, `\x41`, octal) and `"..."...` truncation decode correctly |
| T-P2-06 | unit | `test_parser.py` | sockaddr decoding for AF_INET, AF_INET6, AF_UNIX, AF_NETLINK; errno parsing (`-1 ENETUNREACH (...)`, `-1 EINPROGRESS (...)`) |
| T-P2-07 | unit | `test_process_tree.py` | Synthetic npm → sh → node chain: event from grandchild attributed to `node lib/setup.js`; thread (`CLONE_THREAD`) shares tgid |
| T-P2-08 | unit | `test_events.py` | Evidence file/line/raw correct for normal and resumed calls |
| T-P2-09 | unit | `test_normalize.py` | Collector IP → `collector:8080`; `127.0.0.11:53` → `dns-resolver:53`; IPv6 `[::1]:80`; signatures stable |
| T-P2-10 | unit | `test_real_fixtures.py` | Each real fixture parses with unparsed ratio < 1%; 1.1.0 fixture yields a `file:read:/home/sandbox/.aws/credentials` event attributed to a `node` process; 1.0.0 yields none |
| T-P2-11 | unit | `test_parser_perf.py` | 20k-line synthetic trace parses in < 3 s |
| T-P2-12 | unit | `test_events.py` | `events.jsonl` round-trip (`to_dict` → JSON → `from_dict`) is lossless |
| T-P2-13 | unit | `test_events.py` | Failed execve attempts (ENOENT during PATH search) are `success=false` |

Coverage for `packagescope.trace` ≥ 85%.

## Exit gate

1. All tests pass; coverage target met; ruff clean.
2. Running `scan` on 1.0.0 and 1.1.0 produces `events.jsonl`; the owner can see the credentials
   event with its evidence line.
3. Parse stats for both real fixtures recorded in WORKLOG.

**Delivery (all phases):** every task was committed after its checks ([GIT-WORKFLOW](../GIT-WORKFLOW.md) §2) and pushed to `phase/2-trace-parser`; the PR `phase/2-trace-parser` -> `main` is marked ready with the template filled and Level C outputs pasted; the phase is Done only after the owner merges it (merge commit).

## Reviewer verification (owner)

```powershell
pytest tests/unit -q --cov=packagescope.trace --cov-report=term-missing
packagescope scan datefmt-demo@1.1.0
Select-String -Path runs\<run>\events.jsonl -Pattern "aws/credentials"   # one event, with "evidence"
```

## Out of scope

Rules, verdicts, reports (beyond console counts).

## Pitfalls

- strace may print `<... openat resumed>` with a different pid prefix ordering; key pending calls
  by pid.
- `-yy` can append `<...>` to return values; strip annotations before parsing numbers.
- Don't regex the whole args blob for paths — the first quoted string of `openat` is the path, but
  `execve`'s argv is an array `["node", "x"]`.
