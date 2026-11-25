"""Syscall records -> attributed, normalized events (DATA-CONTRACTS section 3)."""

from __future__ import annotations

import json
import logging
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from packagescope.models import Event, Evidence, ParseStats, ProcessInfo, SyscallRecord
from packagescope.trace import parser
from packagescope.trace.normalize import Normalizer, signature
from packagescope.trace.process_tree import ProcessTree

logger = logging.getLogger(__name__)

EVENTS_FILE = "events.jsonl"
PARSE_STATS_FILE = "parse_stats.json"
PHASES = ("install", "use")

FILE_SYSCALLS = frozenset({"open", "openat", "openat2", "creat"})
EXEC_SYSCALLS = frozenset({"execve", "execveat"})
NET_SYSCALLS = frozenset({"connect", "sendto", "sendmsg"})
INET_FAMILIES = frozenset({"AF_INET", "AF_INET6"})
WRITE_FLAGS = frozenset({"O_WRONLY", "O_RDWR", "O_APPEND", "O_TRUNC"})


def file_action(flags: Iterable[str], created: bool) -> str:
    if created:
        return "create"
    if WRITE_FLAGS.intersection(flags):
        return "write"
    return "read"


def net_outcome(record: SyscallRecord) -> str:
    ret = record.ret_int()
    if ret is not None and ret >= 0:
        return "connected" if record.syscall == "connect" else "sent"
    if record.errno == "EINPROGRESS":
        return "in_progress"
    if record.errno:
        return f"failed:{record.errno}"
    return "failed:unknown"


def _succeeded(record: SyscallRecord) -> bool:
    ret = record.ret_int()
    return ret is not None and ret >= 0


def _classify(
    record: SyscallRecord, normalizer: Normalizer
) -> tuple[str, str, str, dict[str, Any]] | None:
    """(category, action, target, details) or None when the record is not an event."""
    if record.syscall in FILE_SYSCALLS:
        call = parser.decode_open(record)
        if call is None:
            return None
        target, relative = normalizer.resolve(call.path, call.dir_path)
        details: dict[str, Any] = {"flags": call.flags}
        if relative:
            details["relative"] = True
            details["requested"] = call.path
            if call.dir_path:
                details["cwd"] = call.dir_path
        return "file", file_action(call.flags, call.created), target, details
    if record.syscall in EXEC_SYSCALLS:
        call = parser.decode_exec(record)
        if call is None:
            return None
        details = {"argv": call.argv, "envp_count": call.envp_count}
        return "process", "exec", normalizer.path(call.path), details
    if record.syscall in NET_SYSCALLS:
        net = parser.decode_net(record)
        if net is None or net.sockaddr.family not in INET_FAMILIES:
            return None
        addr = net.sockaddr
        details = {
            "address": addr.address,
            "family": addr.family,
            "outcome": net_outcome(record),
            "port": addr.port,
            "protocol": net.protocol,
        }
        action = "connect" if record.syscall == "connect" else "send"
        return "network", action, normalizer.endpoint(addr.family, addr.address, addr.port), details
    return None


def build_events(
    records: list[SyscallRecord],
    *,
    phase: str,
    evidence_file: str,
    phase_start: float | None,
    normalizer: Normalizer,
) -> list[Event]:
    """Events in trace order. Each event carries the program its pid ran *before* the call, so an
    exec is attributed to the program that launched the new one."""
    tree = ProcessTree(records)
    start = phase_start
    if start is None and records:
        start = min(record.ts for record in records)
    events: list[Event] = []
    for record in records:
        classified = _classify(record, normalizer)
        if classified is not None:
            category, action, target, details = classified
            process: ProcessInfo = tree.info(record.pid)
            events.append(
                Event(
                    id=f"{phase}-{len(events) + 1:06d}",
                    phase=phase,
                    category=category,
                    action=action,
                    syscall=record.syscall,
                    ts=record.ts,
                    t_rel_s=round(record.ts - (start or record.ts), 4),
                    pid=record.pid,
                    tgid=tree.tgid(record.pid),
                    process=process,
                    target=target,
                    signature=signature(category, action, target),
                    success=_succeeded(record),
                    retval=record.retval,
                    errno=record.errno,
                    details=details,
                    evidence=Evidence(file=evidence_file, line=record.line, raw=record.raw),
                )
            )
        tree.apply(record)
    return events


def read_phase_marks(path: Path) -> dict[str, float]:
    """``raw/phases.log`` -> {"install_start": ts, ...}. Unknown or broken lines are skipped."""
    marks: dict[str, float] = {}
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return marks
    for line in text.splitlines():
        parts = line.split()
        if len(parts) != 2:
            continue
        try:
            marks.setdefault(parts[0], float(parts[1]))
        except ValueError:
            continue
    return marks


@dataclass
class TraceAnalysis:
    events: list[Event] = field(default_factory=list)
    stats: dict[str, ParseStats] = field(default_factory=dict)
    traces_present: dict[str, bool] = field(default_factory=dict)

    def counts(self) -> dict[str, dict[str, int]]:
        """Events per category per phase (every phase that has a trace)."""
        result: dict[str, dict[str, int]] = {}
        for phase, present in self.traces_present.items():
            if present:
                result[phase] = {"file": 0, "network": 0, "process": 0}
        for event in self.events:
            bucket = result.setdefault(event.phase, {"file": 0, "network": 0, "process": 0})
            bucket[event.category] = bucket.get(event.category, 0) + 1
        return result


def normalizer_for(manifest: dict[str, Any], endpoint_labels: dict[str, str]) -> Normalizer:
    network = manifest.get("network") or {}
    return Normalizer(
        endpoint_labels,
        collector_ip=network.get("collector_ip"),
        run_markers=[manifest.get("run_id") or "", manifest.get("canary") or ""],
    )


def analyze_run(
    run_dir: Path,
    manifest: dict[str, Any],
    endpoint_labels: dict[str, str],
    phases: Iterable[str] = PHASES,
) -> TraceAnalysis:
    """Parse ``raw/<phase>.trace`` for each phase that left a trace."""
    marks = read_phase_marks(run_dir / "raw" / "phases.log")
    normalizer = normalizer_for(manifest, endpoint_labels)
    analysis = TraceAnalysis()
    for phase in phases:
        trace = run_dir / "raw" / f"{phase}.trace"
        present = trace.is_file()
        analysis.traces_present[phase] = present
        if not present:
            continue
        result = parser.parse_file(trace)
        analysis.stats[phase] = result.stats
        analysis.events.extend(
            build_events(
                result.records,
                phase=phase,
                evidence_file=f"raw/{phase}.trace",
                phase_start=marks.get(f"{phase}_start"),
                normalizer=normalizer,
            )
        )
    return analysis


def write_events(path: Path, events: Iterable[Event]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for event in events:
            handle.write(json.dumps(event.to_dict(), ensure_ascii=False, sort_keys=True))
            handle.write("\n")


def read_events(path: Path) -> list[Event]:
    events: list[Event] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                events.append(Event.from_dict(json.loads(line)))
    return events


def write_analysis(run_dir: Path, analysis: TraceAnalysis) -> None:
    write_events(run_dir / EVENTS_FILE, analysis.events)
    stats = {
        "schema_version": "1.0",
        "phases": {phase: stats.to_dict() for phase, stats in sorted(analysis.stats.items())},
    }
    (run_dir / PARSE_STATS_FILE).write_text(
        json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
