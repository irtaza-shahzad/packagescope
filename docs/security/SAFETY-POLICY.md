# Safety Policy

Binding rules for anyone (human or agent) working on PackageScope. Violations are release blockers.

## 1. Package handling

1. **No live malware.** Only the controlled package `datefmt-demo` (written in this repo) and the
   vetted real packages in `targets/catalog.json` may be executed, and only inside the sandbox.
2. **Never execute target code on the host.** Forbidden on the host: `npm install <target>`,
   `npm ci`, `node <target file>`, `require()` of target code, `npm pack` without
   `--ignore-scripts`, `npm run` inside target sources.
3. **Allowed on the host (preparation only):** `npm view <spec> ... --json`,
   `npm pack <spec> --ignore-scripts --pack-destination targets/vendor`,
   `npm install --package-lock-only --ignore-scripts --no-audit --no-fund` and `npm audit --json`
   inside a temporary directory, and Python-based tarball building.
4. **Never publish** controlled packages to any registry.
5. Controlled payloads keep their guard (`PACKAGESCOPE_SANDBOX=1` and `/etc/packagescope-sandbox`)
   and only read the fake files planted by the harness and contact only `203.0.113.10` (reserved,
   unroutable) and `collector`.

## 2. Sandbox guarantees (must hold for every run)

| Guarantee | Mechanism |
|---|---|
| No internet | `packagescope-net` created with `--internal` |
| Least privilege | UID 1001, `--cap-drop ALL`, `--security-opt no-new-privileges`, no `--privileged` |
| Resource limits | `--memory 512m --memory-swap 512m --cpus 1 --pids-limit 256`, `ulimit -f`, timeouts, watchdog |
| Minimal host exposure | Only `<run>/input` (ro copies) and `<run>/raw` mounted; never repo, home, Docker socket |
| Fake secrets only | Per-run random canary, passed on stdin (never in any process environment) and only written to the planted files |
| Disposable | `--rm`; cleanup in `finally`; `env down` removes leftovers |

Weakening any of these requires an ADR and the owner's approval (e.g. strace fallback flags).

## 3. Data handling

- No real credentials, tokens or personal data in the repo, fixtures or reports.
- `runs/` is git-ignored; committed evaluation results contain only fake canaries.
- Reports treat all package-originated data as untrusted and escape it.

## 4. If something goes wrong

If a controlled payload or target code runs on the host by accident: stop, disconnect the network,
check `~/.aws`, `~/.ssh`, `.npmrc` on the host for real credentials and rotate any that exist,
record the incident in WORKLOG, and add a test/guard that prevents recurrence.
