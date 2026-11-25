# Sandbox Specification

Contract for the isolated execution environment. Implemented in Phase 1 (install phase) and Phase 3
(use phase, watchdog). Any change to isolation flags requires an ADR (AGENTS.md rule 4).

## 1. Names and constants

| Item | Value |
|---|---|
| Image | `packagescope-sandbox:latest` (built locally; image ID recorded per run) |
| Base image | `node:22-bookworm-slim` (pin by tag; record digest in ADR-0001 once built) |
| Network | `packagescope-net` — `docker network create --internal --driver bridge packagescope-net` |
| Sandbox container | `packagescope-sbx-<run_id>` |
| Collector container | `packagescope-col-<run_id>`, network alias `collector`, port `8080` |
| Sandbox user | `sandbox`, UID/GID 1001, `HOME=/home/sandbox` |
| Project dir in container | `/sandbox/project` |
| Sandbox marker file | `/etc/packagescope-sandbox` (root-owned, created at image build) |
| Harness | `/opt/packagescope/harness.sh` (entrypoint) |
| Collector | `/opt/packagescope/collector.js` (run with `--entrypoint node`) |
| Input mount | `<run>/input` → `/input` (read-only) |
| Output mount | `<run>/raw` → `/out` (read-write) |
| Collector output | `<run>/raw/collector` → `/out` in the collector container |
| Default timeouts | install 90 s, use 30 s, host watchdog = install + use + 60 s |
| Limits | `--memory 512m --memory-swap 512m --cpus 1 --pids-limit 256`, `ulimit -f 409600` (≈200 MB, 512-byte blocks) |

## 2. Dockerfile (`sandbox/image/Dockerfile`) — reference

```dockerfile
FROM node:22-bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends strace \
 && rm -rf /var/lib/apt/lists/*

RUN groupadd --gid 1001 sandbox \
 && useradd --uid 1001 --gid 1001 --create-home --shell /bin/sh sandbox \
 && mkdir -p /sandbox/project \
 && chown -R sandbox:sandbox /sandbox \
 && echo "packagescope sandbox - disposable analysis container" > /etc/packagescope-sandbox

COPY harness.sh collector.js /opt/packagescope/
RUN sed -i 's/\r$//' /opt/packagescope/harness.sh /opt/packagescope/collector.js \
 && chmod 0755 /opt/packagescope/harness.sh

ENV NPM_CONFIG_UPDATE_NOTIFIER=false \
    NPM_CONFIG_FUND=false \
    NPM_CONFIG_AUDIT=false \
    NPM_CONFIG_OFFLINE=true \
    NPM_CONFIG_LOGLEVEL=warn \
    PACKAGESCOPE_SANDBOX=1

USER sandbox
WORKDIR /sandbox/project
ENTRYPOINT ["/opt/packagescope/harness.sh"]
```

Build: `docker build -t packagescope-sandbox:latest sandbox/image` (needs internet once).

## 3. `docker run` for the sandbox (argument list built by `sandbox.runner`)

```text
docker run --rm -i
  --name packagescope-sbx-<run_id>
  --network packagescope-net
  --init
  --cap-drop ALL
  --security-opt no-new-privileges
  --memory 512m --memory-swap 512m --cpus 1 --pids-limit 256
  -e PS_PHASES=install,use
  -e PS_INSTALL_TIMEOUT=90
  -e PS_USE_TIMEOUT=30
  -v <abs run>/input:/input:ro
  -v <abs run>/raw:/out
  packagescope-sandbox:latest
```

Rules:
- The canary is written to the container's **stdin** (first line; `subprocess.run(...,
  input=canary + "\n")`), never passed with `-e`. An environment variable would stay readable
  in `/proc/1/environ` of the init process even after the harness unsets it, letting package
  code learn the canary without opening the credential files.
- Build as a Python list; never a shell string. Host paths are `Path.resolve()` absolute paths
  (they contain spaces on the owner's machine).
- Never add other mounts. Never `--privileged`, never `--network host`/`bridge`, never mount
  `/var/run/docker.sock`.
- **strace permission fallback** (only if Phase 1 proves strace fails with `--cap-drop ALL`):
  step 1 add `--cap-add SYS_PTRACE`; step 2 (last resort) `--security-opt seccomp=unconfined`.
  Both steps are pre-approved by the owner (STATUS D5) for the **sandbox container only** (never
  the collector). Use the first step that works, and record it with the error message in ADR-0001
  and in the security analysis.

## 4. Harness (`sandbox/image/harness.sh`) — behaviour contract

POSIX `sh` (dash), LF line endings, `set -u` (not `-e`: we must record failures, not abort).

1. `ulimit -f 409600`.
2. Read the canary from the first line of stdin, strip any `\r` (Windows text-mode pipes send
   `\r\n`), log `canary_missing` to `phases.log` if empty, and plant it:
   - `$HOME/.aws/credentials`:
     ```
     [default]
     aws_access_key_id = AKIAPACKAGESCOPEFAKE0
     aws_secret_access_key = <canary>
     ```
   - `$HOME/.ssh/id_rsa`: a fake key block whose body is `<canary>` (not a valid key).
   - `chmod 600` both; directories `700`.
3. Discard the shell variable holding the canary (and `unset PACKAGESCOPE_CANARY` defensively) so
   package code can only learn the canary by reading the files. Traced commands get
   `< /dev/null` as stdin.
4. Create `/sandbox/project/package.json`:
   `{"name":"ps-sandbox-project","version":"0.0.0","private":true}`.
5. Record `harness_start <epoch>` to `/out/phases.log` (epoch via `date +%s.%N`).
6. **Install phase** (if `install` in `$PS_PHASES`):
   ```sh
   echo "install_start $(date +%s.%N)" >> /out/phases.log
   timeout -k 5 "$PS_INSTALL_TIMEOUT" \
     strace -f --seccomp-bpf -ttt -s 256 -yy -o /tmp/packagescope-trace/install.trace \
       -e trace=execve,execveat,open,openat,openat2,creat,connect,sendto,sendmsg,clone,clone3,fork,vfork \
       npm install --offline --no-audit --no-fund /input/package.tgz \
       < /dev/null > /out/install.stdout.log 2> /out/install.stderr.log
   echo $? > /out/install.exit
   echo "install_end $(date +%s.%N)" >> /out/phases.log
   cp /tmp/packagescope-trace/install.trace /out/install.trace   # else log install_trace_missing
   ```
   The trace is written inside the container and copied to `/out` when the phase ends, because
   strace writes line by line and the Docker Desktop bind mount made that ~4x slower (ADR-0001
   verification log). The harness's own `timeout` always fires before the host watchdog, so the
   copy happens even for hanging packages.
7. **Use phase** (if `use` in `$PS_PHASES` **and** install exit was 0 — or install not requested):
   copy `/input/usage.js` to `/sandbox/project/usage.js`, then the same pattern with
   `node usage.js`, writing `use.trace`, `use.exit`, `use.*.log`, `use_start`/`use_end`.
   If the use phase is requested but skipped, log `use_skipped_install_failed` or
   `use_skipped_no_usage_script` to `phases.log`.
8. `echo "harness_end $(date +%s.%N)" >> /out/phases.log`; exit 0.

Exit-code meaning in `*.exit`: `0` completed; `124` timed out (SIGTERM by `timeout`); `137`
killed after grace (`-k`); other non-zero = command failed. Missing file = phase never ran.

Notes:
- npm 10 runs dependency lifecycle scripts (`preinstall`, `install`, `postinstall`) for a local
  tarball install; this is what exposes install-time behaviour. Never pass `--ignore-scripts` in
  the sandbox.
- `NPM_CONFIG_OFFLINE=true` + `--offline` stop npm from contacting a registry. Phase 1 must verify
  that the benign baseline has **zero** `AF_INET` connects during install. If not, find the
  config causing it (update notifier, audit, fund) and disable it; do not filter it in the rules.
- When `timeout` kills strace, traced children may survive briefly; they die when the container's
  init process exits. The trace's last line may be truncated — the parser tolerates it.

## 5. strace options (rationale)

| Option | Why |
|---|---|
| `-f` | Follow forks/threads (npm spawns `sh`, lifecycle scripts spawn `node`; libuv threads do file I/O) |
| `--seccomp-bpf` | Stop the tracee only for the selected syscalls instead of every syscall. Same events recorded, install ~2.4x faster (ADR-0001 verification log). Requires `-f`; strace sets no-new-privs itself, which the container already has |
| `-ttt` | Absolute epoch timestamps with microseconds → easy relative times |
| `-s 256` | Enough string length for paths and argv; bounds trace size |
| `-yy` | Annotate file descriptors with paths/socket details (helps evidence) |
| `-o <file>` | Separate trace per phase |
| `-e trace=...` | Only syscalls needed for the rules: process creation/exec, file open/create, network connect/send |

`-ff` (one file per pid) is **not** used; `-f` with a single file keeps ordering simple.

## 6. Collector (`sandbox/image/collector.js`)

- Plain Node.js `http` server, no dependencies, listens on `0.0.0.0:8080`.
- For every request: read body up to 64 KiB (excess discarded, `truncated: true`), respond
  `200 ok`, append one JSON line to `/out/collector.jsonl`:
  ```json
  {"ts": 1764061234.512, "method": "POST", "path": "/collect", "remote": "172.19.0.3",
   "headers": {"content-type": "application/json"}, "body_b64": "eyJ...", "body_len": 87, "truncated": false}
  ```
- Creates `/out/collector.jsonl` empty before listening, so analysis can tell "no requests"
  (empty file) from "collector broken" (no file → `collector_unavailable`).
- Prints `READY` to stdout once listening. The runner polls `docker logs` for `READY` (max 10 s).
- Exits 0 on SIGTERM (Node as PID 1 has no default handler, so `docker stop` would otherwise wait
  for the grace period). Output path can be overridden with `PS_COLLECTOR_OUT` (tests only).
- Runs as `sandbox` user. Started per run:
  ```text
  docker run -d --rm --name packagescope-col-<run_id> --network packagescope-net
    --network-alias collector --cap-drop ALL --security-opt no-new-privileges
    --memory 128m --pids-limit 64 -v <abs run>/raw/collector:/out
    --entrypoint node packagescope-sandbox:latest /opt/packagescope/collector.js
  ```
- After the sandbox exits: `docker stop -t 2 packagescope-col-<run_id>`.
- The collector's IP (`docker inspect`) is stored in `manifest.json` → `network.collector_ip` and
  used to normalize `connect()` targets to `collector:8080`.

## 7. Host-side runner responsibilities

1. Validate spec, resolve catalog entry, verify tarball SHA-256.
2. Create `runs/<run_id>/{input,raw/collector}`; copy tarball → `input/package.tgz`, usage script
   → `input/usage.js`.
3. Generate canary: `PSCANARY-<run_id>-<16 hex from secrets.token_hex(8)>`.
4. Ensure network exists (create if missing) and image exists (else exit 4 with remediation).
   Refuse the run (exit 4, before the run directory is created) if any container is already
   attached to `packagescope-net`: every collector uses the alias `collector`, so a concurrent or
   leftover one makes the name resolve to two addresses and delivery evidence can go to the wrong
   collector. Scans therefore run one at a time; `env down` removes leftovers.
5. Start collector; wait for READY; inspect IP. Re-check that the collector is the only container
   on the network (closes the race with a scan that started at the same moment); otherwise remove
   it and refuse as in step 4.
6. Run sandbox with `subprocess.run(args, timeout=watchdog)`. On `TimeoutExpired`:
   `docker kill packagescope-sbx-<run_id>`, record `watchdog_fired`.
7. Stop collector. In `finally`: force-remove both containers if still present.
8. Write `manifest.json` (DATA-CONTRACTS §2), then hand off to analysis.

## 8. Isolation verification tests (Phase 1)

| Test | Method | Expected |
|---|---|---|
| T-P1-02 egress blocked | In sandbox: `node -e` connect to `1.1.1.1:443` and `http://example.com` with 3 s timeout | Both fail (ENETUNREACH/EAI_AGAIN/timeout) |
| T-P1-03 collector reachable | In sandbox: POST to `http://collector:8080/probe` | 200; line in `collector.jsonl` |
| T-P1-08 hardening | `docker inspect` of a running sandbox + `id -u` inside | uid 1001; CapDrop ALL; NoNewPrivileges; memory/pids limits set; only two mounts |
| T-P1-09 canary | Run a probe script as the "usage script" | Files contain canary; `process.env` lacks it |
