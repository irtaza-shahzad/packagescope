"""Constants (image, network, timeouts) and repository-root discovery."""

from __future__ import annotations

from pathlib import Path

SANDBOX_IMAGE = "packagescope-sandbox:latest"
SANDBOX_NETWORK = "packagescope-net"
CONTAINER_PREFIX = "packagescope-"
SANDBOX_CONTEXT = Path("sandbox") / "image"

DEFAULT_INSTALL_TIMEOUT_S = 90
DEFAULT_USE_TIMEOUT_S = 30
WATCHDOG_MARGIN_S = 60
COLLECTOR_READY_TIMEOUT_S = 10

SANDBOX_MEMORY = "512m"
SANDBOX_CPUS = 1.0
SANDBOX_PIDS_LIMIT = 256
SANDBOX_FILE_SIZE_BLOCKS = 409600
COLLECTOR_MEMORY = "128m"
COLLECTOR_PIDS_LIMIT = 64
COLLECTOR_PORT = 8080

DEFAULT_RUNS_DIR = "runs"
DEFAULT_FORMATS = "json,md,html"
DEFAULT_PHASES = "install,use"

CATALOG_FILE = Path("targets") / "catalog.json"
LOCK_FILE = Path("targets") / "catalog.lock.json"


class RepoRootError(Exception):
    """The PackageScope repository root could not be found."""


def is_repo_root(path: Path) -> bool:
    return (path / "pyproject.toml").is_file() and (path / CATALOG_FILE).is_file()


def find_repo_root(start: Path | None = None, override: Path | str | None = None) -> Path:
    """Return the repository root: `override` if given, else the first ancestor of `start`
    (default: CWD) containing `pyproject.toml` and `targets/catalog.json`."""
    if override is not None:
        root = Path(override).resolve()
        if not is_repo_root(root):
            raise RepoRootError(
                f"'{root}' is not a PackageScope repository (needs pyproject.toml and "
                f"{CATALOG_FILE.as_posix()})"
            )
        return root
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if is_repo_root(candidate):
            return candidate
    raise RepoRootError(
        f"no PackageScope repository found at or above '{current}' -> run from the project "
        "folder or pass --repo-root"
    )
