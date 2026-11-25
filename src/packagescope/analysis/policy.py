"""Policy loading (DETECTION-RULES section 2)."""

from __future__ import annotations

import hashlib
import tomllib
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

DEFAULT_POLICY_PATH = Path(__file__).resolve().parent.parent / "policy" / "default_policy.toml"


class PolicyError(Exception):
    """The policy file is missing or malformed (environment error, exit 4)."""


@dataclass(frozen=True)
class Policy:
    path: Path
    sha256: str
    sensitive_patterns: tuple[str, ...]
    install_allowed: tuple[str, ...]
    use_allowed: tuple[str, ...]
    endpoint_labels: dict[str, str]
    noise_prefixes: tuple[str, ...]

    def is_sensitive(self, path: str) -> bool:
        return any(fnmatchcase(path, pattern) for pattern in self.sensitive_patterns)

    def is_noise(self, path: str) -> bool:
        return path.startswith(self.noise_prefixes)

    def allowed_programs(self, phase: str) -> tuple[str, ...]:
        return self.install_allowed if phase == "install" else self.use_allowed

    def manifest_entry(self, repo_root: Path | None = None) -> dict[str, str]:
        shown = self.path
        if repo_root is not None:
            try:
                shown = self.path.resolve().relative_to(repo_root.resolve())
            except ValueError:
                shown = self.path
        return {"path": shown.as_posix(), "sha256": self.sha256}


def _strings(table: dict[str, Any], key: str, where: str) -> tuple[str, ...]:
    value = table.get(key, [])
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise PolicyError(f"policy: {where}.{key} must be a list of strings")
    return tuple(value)


def load_policy(path: Path | None = None) -> Policy:
    path = path or DEFAULT_POLICY_PATH
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise PolicyError(f"cannot read policy {path}: {exc}") from exc
    try:
        doc = tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise PolicyError(f"policy {path} is not valid TOML: {exc}") from exc
    sensitive = doc.get("sensitive_files", {})
    processes = doc.get("processes", {})
    labels = doc.get("network", {}).get("endpoint_labels", {})
    noise = doc.get("noise", {})
    if not isinstance(labels, dict) or not all(isinstance(v, str) for v in labels.values()):
        raise PolicyError("policy: network.endpoint_labels must map strings to strings")
    return Policy(
        path=path,
        sha256=hashlib.sha256(data).hexdigest(),
        sensitive_patterns=_strings(sensitive, "patterns", "sensitive_files"),
        install_allowed=_strings(processes, "install_allowed", "processes"),
        use_allowed=_strings(processes, "use_allowed", "processes"),
        endpoint_labels=dict(labels),
        noise_prefixes=_strings(noise, "file_prefixes", "noise"),
    )
