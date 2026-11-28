# Set up PackageScope on Windows

PackageScope runs npm package code only in an isolated Docker container. The host prepares
tarballs and recorded advisories before scanning. Finish the preparation steps while connected
to the internet; scans and reports then work offline.

## Prerequisites

- Windows 10 or 11 with Docker Desktop using the WSL2 backend. Start Docker Desktop and wait for
  **Engine running** before building the image or scanning.
- Python 3.11 or newer, available as `python`; Git; Windows PowerShell 5.1 or newer.
- Node.js and npm for `packagescope prep` only. They do not run target package code on the host.
- Access to the private [PackageScope repository](https://github.com/irtaza-shahzad/packagescope).
  If cloning fails with an authentication error, sign in to GitHub with Git Credential Manager or
  `gh auth login`, then retry.

Check installed tools in PowerShell:

```powershell
python --version
git --version
node --version
npm --version
docker version
```

## Install and prepare

The path may contain spaces. Quote it whenever you pass it as a command argument.

```powershell
git clone https://github.com/irtaza-shahzad/packagescope.git "D:\PackageScope Demo"
Set-Location "D:\PackageScope Demo"
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
packagescope --version
packagescope env build
packagescope env up
packagescope prep
packagescope doctor
```

`setup.ps1` creates `.venv`, upgrades pip, and installs PackageScope with its test tools. The
activation command is separate because a PowerShell script cannot leave its own environment
active in the calling terminal. In a new terminal, run `.\.venv\Scripts\Activate.ps1` again.
`env build` creates the sandbox image. `env up` creates the internal Docker network. `prep`
builds controlled tarballs, vendors the selected real tarballs, records `npm audit` output, and
updates the lock file. `doctor` should report PASS for the CLI, daemon, image, internal network,
strace, tarballs, advisories, Python and Jinja2.

Run a first scan:

```powershell
packagescope scan datefmt-demo@1.0.0
```

The command prints the report path. Open its `report.html`, or read `report.md` in a text editor.
For command examples and exit codes, see [USAGE.md](USAGE.md).

## Offline operation

After setup, image build and prep complete, disconnecting Wi-Fi does not stop `scan`, `compare`,
`advisory`, `report`, `evaluate`, or the demo. The Docker network is internal; package code in the
sandbox cannot reach the public npm registry. Keep the prepared `targets/dist/` and
`targets/vendor/` tarballs, `targets/advisories/` snapshots, and the local image. Re-running
`prep` to fetch or refresh real packages needs internet. `packagescope report <run-dir>` only
re-renders saved JSON and does not run the package again.

## Troubleshooting

| Symptom | Action |
|---|---|
| PowerShell blocks `setup.ps1` or activation | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then rerun the command. |
| `python` not found or version below 3.11 | Install Python 3.11+ and reopen PowerShell; `setup.ps1 -Python <path-to-python.exe>` can select it explicitly. |
| Docker daemon not reachable | Start Docker Desktop, wait for Engine running, then retry `packagescope doctor`. |
| Sandbox image or network missing | Run `packagescope env build` and `packagescope env up`, then `packagescope doctor`. |
| Tarball or advisory missing | With internet available, run `packagescope prep` again. |
| `/bin/sh^M` or `bad interpreter` in the container | Keep shell files with LF endings; check `.gitattributes`, then rebuild with `packagescope env build --no-cache`. |
| `strace` permission failure | Check `packagescope doctor` and Docker Desktop's WSL2 backend; see [ADR-0001](../decisions/ADR-0001-strace-in-docker.md) for the documented container-only fallback. Do not alter host security settings. |
| Port 8080 is occupied | The collector listens only inside the Docker network; inspect running `packagescope-*` containers with `packagescope env status`, then use `packagescope env down` if a previous run was interrupted. |
| Re-running an evaluation rejects its output directory | Use a new `--out` directory or omit it for a timestamped result directory. |

The [safety policy](../security/SAFETY-POLICY.md) explains the host and sandbox boundary.
