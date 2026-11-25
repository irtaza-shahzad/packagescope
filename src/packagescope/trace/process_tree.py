"""Attribute syscalls to programs by replaying clone/fork/vfork/execve in trace order."""

from __future__ import annotations

from dataclasses import dataclass, field

from packagescope.models import ProcessInfo, SyscallRecord
from packagescope.trace.parser import decode_exec, decode_spawn


@dataclass
class _Program:
    exe: str | None
    argv: list[str] = field(default_factory=list)


class ProcessTree:
    """exe/argv live on the thread group, so every thread of a process reports the same program.

    Spawn links are collected up front because a ``vfork``/``clone`` that strace splits into
    unfinished/resumed halves only reveals the child pid after the child has already run.
    """

    def __init__(self, records: list[SyscallRecord] | None = None) -> None:
        self.root: int | None = None
        self.parent: dict[int, int] = {}
        self._tgid: dict[int, int] = {}
        self._programs: dict[int, _Program] = {}
        self._links: dict[int, tuple[int, bool]] = {}
        for record in records or []:
            spawn = decode_spawn(record)
            if spawn is not None and spawn.child not in self._links:
                self._links[spawn.child] = (record.pid, spawn.thread)

    def _ensure(self, pid: int) -> None:
        if pid in self._tgid:
            return
        link = self._links.get(pid)
        if link is not None and link[0] != pid:
            self._add_child(link[0], pid, link[1])
            return
        if self.root is None:
            self.root = pid
        self._tgid[pid] = pid
        self._programs[pid] = _Program(None)

    def _add_child(self, parent: int, child: int, thread: bool) -> None:
        self._ensure(parent)
        self.parent[child] = parent
        parent_tgid = self._tgid[parent]
        if thread:
            self._tgid[child] = parent_tgid
        else:
            self._tgid[child] = child
            program = self._programs[parent_tgid]
            self._programs[child] = _Program(program.exe, list(program.argv))

    def tgid(self, pid: int) -> int:
        self._ensure(pid)
        return self._tgid[pid]

    def info(self, pid: int) -> ProcessInfo:
        self._ensure(pid)
        program = self._programs[self._tgid[pid]]
        return ProcessInfo(pid=pid, exe=program.exe, argv=list(program.argv))

    def apply(self, record: SyscallRecord) -> None:
        """Update the tree after ``record`` (call after attributing the record itself)."""
        self._ensure(record.pid)
        spawn = decode_spawn(record)
        if spawn is not None:
            if spawn.child not in self._tgid:
                self._add_child(record.pid, spawn.child, spawn.thread)
            return
        if record.syscall in ("execve", "execveat") and record.ret_int() == 0:
            call = decode_exec(record)
            if call is not None:
                self._programs[self._tgid[record.pid]] = _Program(call.path, list(call.argv))
