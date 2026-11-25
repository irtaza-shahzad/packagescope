# Phase 0 — Repository Bootstrap and Tooling

| Field | Value |
|---|---|
| Milestone at exit | M0 Skeleton |
| Day / effort | D1 Wed morning, ~1.5 h |
| Branch | `phase/0-bootstrap` |
| Depends on | Owner has created the GitHub repo (or agent works locally) |

## Goal

A clean, installable Python package with a CLI skeleton, test harness, lint config and CI, so every
later phase starts from a green baseline.

## Read before starting

`AGENTS.md`, `docs/architecture/REPOSITORY-LAYOUT.md`, `docs/architecture/CLI-SPEC.md` §1–3,
`docs/testing/TEST-STRATEGY.md`.

## Tasks

- [ ] **P0.1 `pyproject.toml`** (setuptools, `src/` layout):
  ```toml
  [build-system]
  requires = ["setuptools>=68"]
  build-backend = "setuptools.build_meta"

  [project]
  name = "packagescope"
  version = "0.1.0.dev0"
  description = "Review npm packages with recorded advisories and sandboxed behaviour monitoring"
  readme = "README.md"
  requires-python = ">=3.11"
  dependencies = ["jinja2>=3.1"]

  [project.optional-dependencies]
  dev = ["pytest>=8", "pytest-cov>=5", "ruff>=0.6", "jsonschema>=4.21"]

  [project.scripts]
  packagescope = "packagescope.cli:main"

  [tool.setuptools.packages.find]
  where = ["src"]

  [tool.setuptools.package-data]
  packagescope = ["policy/*.toml", "report/templates/*"]

  [tool.ruff]
  line-length = 100
  target-version = "py311"

  [tool.ruff.lint]
  select = ["E", "F", "W", "I", "B", "UP", "S", "SIM"]
  ignore = ["S603", "S607"]   # subprocess with list args is the intended pattern (ADR-0002)

  [tool.ruff.lint.per-file-ignores]
  "tests/**" = ["S101"]

  [tool.pytest.ini_options]
  testpaths = ["tests"]
  markers = ["docker: requires Docker Desktop and the sandbox image (run with --docker)"]
  ```
  `src/packagescope/__init__.py` defines `__version__ = "0.1.0.dev0"` (keep in sync with pyproject).
- [ ] **P0.2 Directory skeleton** exactly as REPOSITORY-LAYOUT (create packages with
  `__init__.py`; empty folders get a `.gitkeep` only where needed: `targets/vendor/`,
  `targets/advisories/`, `tests/fixtures/*`, `evaluation/results/final/`).
- [ ] **P0.3 CLI skeleton** (`cli.py`, `__main__.py`): argparse with global options and **all**
  subcommands from CLI-SPEC (`doctor`, `env`, `prep`, `list`, `scan`, `compare`, `report`,
  `advisory`, `evaluate`) with their options declared. Unimplemented commands print
  `"<command>: not implemented yet (planned in Phase N)"` to stderr and return 4. `main(argv=None)
  -> int` returns the exit code; `__main__` calls `sys.exit(main())`.
- [ ] **P0.4 Test harness**: `tests/conftest.py` adds `--docker` option; tests marked
  `@pytest.mark.docker` are skipped unless `--docker` is given. Smoke tests in
  `tests/unit/test_cli_smoke.py`.
- [ ] **P0.5 CI**: `.github/workflows/ci.yml`:
  ```yaml
  name: ci
  on: [push, pull_request]
  jobs:
    test:
      runs-on: ubuntu-latest
      strategy:
        matrix:
          python-version: ["3.11", "3.13"]
      steps:
        - uses: actions/checkout@v4
        - uses: actions/setup-python@v5
          with:
            python-version: ${{ matrix.python-version }}
        - run: pip install -e ".[dev]"
        - run: ruff check .
        - run: ruff format --check .
        - run: pytest --cov=packagescope --cov-report=term-missing
  ```
- [ ] **P0.6 `scripts/setup.ps1`**: creates `.venv` if missing, activates, upgrades pip, installs
  `-e ".[dev]"`, prints next steps. Must work in Windows PowerShell 5.1 (no `&&`).
- [ ] **P0.7** Update `README.md` "Quick start" if anything differs; update `STATUS.md`,
  `WORKLOG.md`, `CHANGELOG.md`.

## Deliverables

`pyproject.toml`, `src/packagescope/**` skeleton, `tests/conftest.py`, `tests/unit/test_cli_smoke.py`,
`.github/workflows/ci.yml`, `scripts/setup.ps1`.

## Required tests

| ID | Level | File | Asserts |
|---|---|---|---|
| T-P0-01 | unit | `test_cli_smoke.py` | `main(["--version"])` exits 0 and prints `packagescope 0.1.0.dev0` (read from `__version__`) |
| T-P0-02 | unit | `test_cli_smoke.py` | `--help` output lists every subcommand in CLI-SPEC |
| T-P0-03 | unit | `test_cli_smoke.py` | A stub command returns 4 and names its planned phase |
| T-P0-04 | unit | `test_conftest.py` | A dummy `@pytest.mark.docker` test is skipped without `--docker` (use `pytester` or check collection) |
| T-P0-05 | unit | `test_repo_hygiene.py` | `.gitattributes` contains `*.sh text eol=lf`; no file under `sandbox/` contains `\r\n` (passes trivially now, protects later) |

## Exit gate (all must hold)

1. `pip install -e ".[dev]"` succeeds in a fresh venv.
2. `packagescope --version` and `python -m packagescope --version` print the version.
3. `pytest` → all pass; `ruff check .` and `ruff format --check .` → clean.
4. Directory skeleton matches REPOSITORY-LAYOUT.
5. STATUS/WORKLOG/CHANGELOG updated.

**Delivery (all phases):** every task was committed after its checks ([GIT-WORKFLOW](../GIT-WORKFLOW.md) §2) and pushed to `phase/0-bootstrap`; the PR `phase/0-bootstrap` -> `main` is marked ready with the template filled and Level C outputs pasted; the phase is Done only after the owner merges it (merge commit).

## Reviewer verification (owner, PowerShell)

```powershell
cd "D:\Projects\Semester-Work\Semester 7\Information Security\Project"
.\scripts\setup.ps1
packagescope --version            # expect: packagescope 0.1.0.dev0
packagescope --help               # expect: all 9 subcommands listed
packagescope scan x@1.0.0; $LASTEXITCODE   # expect: "not implemented yet (planned in Phase 3)", 4
pytest -q                         # expect: all passed (docker tests skipped)
ruff check .; ruff format --check .
```
After pushing: GitHub Actions run is green.

## Out of scope for this phase

Any Docker, parsing or rule logic.

## Pitfalls

- PowerShell execution policy may block `setup.ps1`: run
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once (owner decision).
- Do not add dependencies beyond ADR-0002.
