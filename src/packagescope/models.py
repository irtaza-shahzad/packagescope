"""Shared dataclasses (DATA-CONTRACTS §3-4).

Every model round-trips through ``to_dict()`` / ``from_dict()`` without loss so that
``events.jsonl`` can be re-read by later phases (rules, comparison, reports).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class SyscallRecord:
    """One syscall as written by strace, with unfinished/resumed halves already merged.

    ``args`` holds the top-level argument texts exactly as strace printed them (quoted strings
    still quoted); decoding is done per syscall by :mod:`packagescope.trace.parser`.
    ``retval`` is ``None`` when the call never returned in the trace (process killed or trace cut).
    """

    pid: int
    ts: float
    syscall: str
    args: list[str]
    retval: str | None
    errno: str | None
    line: int
    raw: str
    ret_annotation: str | None = None
    resumed: bool = False

    @property
    def returned(self) -> bool:
        return self.retval is not None and self.retval != "?"

    def ret_int(self) -> int | None:
        if not self.returned:
            return None
        try:
            return int(self.retval, 0)  # type: ignore[arg-type]
        except ValueError:
            return None

    def to_dict(self) -> dict[str, Any]:
        return {
            "args": list(self.args),
            "errno": self.errno,
            "line": self.line,
            "pid": self.pid,
            "raw": self.raw,
            "resumed": self.resumed,
            "ret_annotation": self.ret_annotation,
            "retval": self.retval,
            "syscall": self.syscall,
            "ts": self.ts,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SyscallRecord:
        return cls(
            pid=int(data["pid"]),
            ts=float(data["ts"]),
            syscall=str(data["syscall"]),
            args=list(data["args"]),
            retval=data.get("retval"),
            errno=data.get("errno"),
            line=int(data["line"]),
            raw=str(data["raw"]),
            ret_annotation=data.get("ret_annotation"),
            resumed=bool(data.get("resumed", False)),
        )


@dataclass
class ProcessInfo:
    """The program a pid was running when an event happened."""

    pid: int
    exe: str | None
    argv: list[str]

    def display(self) -> str:
        if self.argv:
            return " ".join(self.argv)
        return self.exe or f"pid {self.pid}"

    def to_dict(self) -> dict[str, Any]:
        return {"argv": list(self.argv), "exe": self.exe, "pid": self.pid}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ProcessInfo:
        return cls(pid=int(data["pid"]), exe=data.get("exe"), argv=list(data.get("argv") or []))


@dataclass
class Evidence:
    file: str
    line: int
    raw: str

    def to_dict(self) -> dict[str, Any]:
        return {"file": self.file, "line": self.line, "raw": self.raw}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Evidence:
        return cls(file=str(data["file"]), line=int(data["line"]), raw=str(data["raw"]))


@dataclass
class Event:
    """A security-relevant syscall attributed to a process (DATA-CONTRACTS §3)."""

    id: str
    phase: str
    category: str
    action: str
    syscall: str
    ts: float
    t_rel_s: float
    pid: int
    tgid: int
    process: ProcessInfo
    target: str
    signature: str
    success: bool
    retval: str | None
    errno: str | None
    details: dict[str, Any]
    evidence: Evidence

    def to_dict(self) -> dict[str, Any]:
        return {
            "action": self.action,
            "category": self.category,
            "details": self.details,
            "errno": self.errno,
            "evidence": self.evidence.to_dict(),
            "id": self.id,
            "phase": self.phase,
            "pid": self.pid,
            "process": self.process.to_dict(),
            "retval": self.retval,
            "signature": self.signature,
            "success": self.success,
            "syscall": self.syscall,
            "t_rel_s": self.t_rel_s,
            "target": self.target,
            "tgid": self.tgid,
            "ts": self.ts,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Event:
        return cls(
            id=str(data["id"]),
            phase=str(data["phase"]),
            category=str(data["category"]),
            action=str(data["action"]),
            syscall=str(data["syscall"]),
            ts=float(data["ts"]),
            t_rel_s=float(data["t_rel_s"]),
            pid=int(data["pid"]),
            tgid=int(data["tgid"]),
            process=ProcessInfo.from_dict(data["process"]),
            target=str(data["target"]),
            signature=str(data["signature"]),
            success=bool(data["success"]),
            retval=data.get("retval"),
            errno=data.get("errno"),
            details=dict(data.get("details") or {}),
            evidence=Evidence.from_dict(data["evidence"]),
        )


@dataclass
class Finding:
    """A rule violation deduplicated by (rule_id, phase, target) (DATA-CONTRACTS §5)."""

    id: str
    rule_id: str
    rule_name: str
    severity: str
    phase: str
    title: str
    description: str
    target: str
    process: ProcessInfo | None
    first_t_rel_s: float
    count: int
    event_ids: list[str]
    evidence: list[dict[str, Any]]
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def key(self) -> tuple[str, str, str]:
        return (self.rule_id, self.phase, self.target)

    def to_dict(self) -> dict[str, Any]:
        return {
            "count": self.count,
            "description": self.description,
            "event_ids": list(self.event_ids),
            "evidence": [dict(item) for item in self.evidence],
            "extra": dict(self.extra),
            "first_t_rel_s": self.first_t_rel_s,
            "id": self.id,
            "phase": self.phase,
            "process": self.process.to_dict() if self.process is not None else None,
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "severity": self.severity,
            "target": self.target,
            "title": self.title,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Finding:
        process = data.get("process")
        return cls(
            id=str(data["id"]),
            rule_id=str(data["rule_id"]),
            rule_name=str(data["rule_name"]),
            severity=str(data["severity"]),
            phase=str(data["phase"]),
            title=str(data["title"]),
            description=str(data["description"]),
            target=str(data["target"]),
            process=ProcessInfo.from_dict(process) if process else None,
            first_t_rel_s=float(data["first_t_rel_s"]),
            count=int(data["count"]),
            event_ids=list(data.get("event_ids") or []),
            evidence=[dict(item) for item in data.get("evidence") or []],
            extra=dict(data.get("extra") or {}),
        )


@dataclass
class ParseStats:
    """Per-trace parse accounting. ``unparsed_ratio`` >= 1% makes a phase ``error``."""

    lines: int = 0
    parsed: int = 0
    ignored: int = 0
    unparsed: int = 0
    unparsed_samples: list[str] = field(default_factory=list)

    MAX_SAMPLES = 5

    @property
    def unparsed_ratio(self) -> float:
        if self.lines == 0:
            return 0.0
        return round(self.unparsed / self.lines, 6)

    def add_unparsed(self, line_no: int, text: str) -> None:
        self.unparsed += 1
        if len(self.unparsed_samples) < self.MAX_SAMPLES:
            self.unparsed_samples.append(f"{line_no}: {text[:200]}")

    def to_dict(self) -> dict[str, Any]:
        return {
            "ignored": self.ignored,
            "lines": self.lines,
            "parsed": self.parsed,
            "unparsed": self.unparsed,
            "unparsed_ratio": self.unparsed_ratio,
            "unparsed_samples": list(self.unparsed_samples),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ParseStats:
        return cls(
            lines=int(data.get("lines", 0)),
            parsed=int(data.get("parsed", 0)),
            ignored=int(data.get("ignored", 0)),
            unparsed=int(data.get("unparsed", 0)),
            unparsed_samples=list(data.get("unparsed_samples") or []),
        )


@dataclass
class ObservedAction:
    """Events deduplicated by (phase, signature) (DATA-CONTRACTS §4)."""

    signature: str
    category: str
    action: str
    target: str
    phase: str
    count: int
    first_t_rel_s: float
    success_count: int
    processes: list[str]
    rule_ids: list[str]
    event_ids: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "action": self.action,
            "category": self.category,
            "count": self.count,
            "event_ids": list(self.event_ids),
            "first_t_rel_s": self.first_t_rel_s,
            "phase": self.phase,
            "processes": list(self.processes),
            "rule_ids": list(self.rule_ids),
            "signature": self.signature,
            "success_count": self.success_count,
            "target": self.target,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ObservedAction:
        return cls(
            signature=str(data["signature"]),
            category=str(data["category"]),
            action=str(data["action"]),
            target=str(data["target"]),
            phase=str(data["phase"]),
            count=int(data["count"]),
            first_t_rel_s=float(data["first_t_rel_s"]),
            success_count=int(data["success_count"]),
            processes=list(data.get("processes") or []),
            rule_ids=list(data.get("rule_ids") or []),
            event_ids=list(data.get("event_ids") or []),
        )
