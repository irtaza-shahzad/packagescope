"""Stable targets and signatures so events from different runs compare equal."""

from __future__ import annotations

import ipaddress
import posixpath
from collections.abc import Iterable, Mapping

from packagescope import config

RUN_PLACEHOLDER = "<run>"


def signature(category: str, action: str, target: str) -> str:
    return f"{category}:{action}:{target}"


def endpoint_key(family: str, address: str | None, port: int | None) -> str:
    """``ip:port`` (IPv6 as ``[addr]:port``; IPv4-mapped IPv6 shown as plain IPv4)."""
    addr = address or "?"
    shown_port = "?" if port is None else str(port)
    if family == "AF_INET6":
        try:
            parsed = ipaddress.IPv6Address(addr)
        except ValueError:
            return f"[{addr}]:{shown_port}"
        if parsed.ipv4_mapped is not None:
            return f"{parsed.ipv4_mapped}:{shown_port}"
        return f"[{parsed.compressed}]:{shown_port}"
    return f"{addr}:{shown_port}"


class Normalizer:
    def __init__(
        self,
        endpoint_labels: Mapping[str, str] | None = None,
        *,
        collector_ip: str | None = None,
        run_markers: Iterable[str] = (),
    ) -> None:
        self.labels: dict[str, str] = dict(endpoint_labels or {})
        if collector_ip:
            self.labels[f"{collector_ip}:{config.COLLECTOR_PORT}"] = (
                f"collector:{config.COLLECTOR_PORT}"
            )
        self.run_markers = sorted({m for m in run_markers if m}, key=len, reverse=True)

    def endpoint(self, family: str, address: str | None, port: int | None) -> str:
        key = endpoint_key(family, address, port)
        return self.labels.get(key, key)

    def path(self, path: str) -> str:
        for marker in self.run_markers:
            path = path.replace(marker, RUN_PLACEHOLDER)
        if not path:
            return path
        normalized = posixpath.normpath(path)
        if normalized.startswith("//"):
            normalized = "/" + normalized.lstrip("/")
        return normalized

    def resolve(self, path: str, base: str | None) -> tuple[str, bool]:
        """Join a relative path to its directory when known. Returns (path, was_relative)."""
        if path.startswith("/"):
            return self.path(path), False
        if base and base.startswith("/"):
            return self.path(posixpath.join(base, path)), True
        return self.path(path), True
