"""strace text parser for traces written with ``-f -ttt -s 256 -yy`` (SANDBOX-SPEC section 5).

Line shapes::

    <pid> <epoch> <syscall>(<args>) = <ret>[<annotation>] [<ERRNO> (<text>)]
    <pid> <epoch> <syscall>(<partial args> <unfinished ...>
    <pid> <epoch> <... <syscall> resumed><rest of args>) = <ret> ...
    <pid> <epoch> --- SIGCHLD {...} ---
    <pid> <epoch> +++ exited with 0 +++

The parser never raises on bad input: anything it cannot read is counted as ``unparsed``.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from pathlib import Path

from packagescope.models import ParseStats, SyscallRecord

logger = logging.getLogger(__name__)

UNFINISHED = " <unfinished ...>"
RESUMED_JOIN = " ... "

_LINE_RE = re.compile(r"^(?:(?P<pid>\d+)\s+)?(?P<ts>\d+\.\d+)\s+(?P<body>.*)$")
_CALL_RE = re.compile(r"^(?P<name>[a-z_][a-z0-9_]*)\((?P<rest>.*)$")
_RESUMED_RE = re.compile(r"^<\.\.\. (?P<name>[a-z_][a-z0-9_]*) resumed>(?P<rest>.*)$")
_RET_RE = re.compile(r"^(?P<ret>-?\d+|0x[0-9a-fA-F]+|\?)(?P<tail>.*)$")
_ERRNO_RE = re.compile(r"^\s+(?P<errno>E[A-Z0-9_]+)\s+\(.*\)\s*$")

# Annotations from -yy may contain '->' (socket endpoints), so '>' alone does not close them.
_TOKEN_RE = re.compile(
    r'"(?:[^"\\]|\\.)*"(?:\.\.\.)?'
    r"|<(?:->|[^<>])*>"
    r"|[\[\]{}(),]"
    r'|[^"\[\]{}(),<]+'
    r"|<"
)

_OPEN_CLOSE = {"(": 1, "[": 1, "{": 1, ")": -1, "]": -1, "}": -1}


@dataclass
class ParseResult:
    records: list[SyscallRecord]
    stats: ParseStats
    first_ts: float | None
    root_pid: int | None
    exits: dict[int, str] = field(default_factory=dict)


@dataclass
class _Pending:
    name: str
    partial: str
    line: int
    ts: float
    raw: str


def split_args(text: str) -> list[str] | None:
    """Split a syscall argument list at top-level commas. ``None`` if brackets are unbalanced."""
    parts: list[str] = []
    depth = 0
    start = 0
    for match in _TOKEN_RE.finditer(text):
        piece = match.group()
        delta = _OPEN_CLOSE.get(piece)
        if delta is not None:
            depth += delta
            if depth < 0:
                return None
        elif piece == "," and depth == 0:
            parts.append(text[start : match.start()].strip())
            start = match.end()
    if depth != 0:
        return None
    last = text[start:].strip()
    if last or parts:
        parts.append(last)
    return parts


def _split_call(text: str) -> tuple[list[str], str, str | None, str | None] | None:
    """``text`` is everything after ``<syscall>(``. Returns (args, retval, annotation, errno)."""
    idx = text.rfind(") = ")
    if idx < 0:
        return None
    args = split_args(text[:idx])
    if args is None:
        return None
    ret_match = _RET_RE.match(text[idx + 4 :])
    if ret_match is None:
        return None
    retval = ret_match.group("ret")
    tail = ret_match.group("tail")
    annotation: str | None = None
    errno: str | None = None
    if tail.startswith("<"):
        annotation = tail[1:-1] if tail.endswith(">") else tail[1:]
    else:
        err_match = _ERRNO_RE.match(tail)
        if err_match is not None:
            errno = err_match.group("errno")
    return args, retval, annotation, errno


def parse_lines(lines: list[str] | tuple[str, ...]) -> ParseResult:
    """Parse trace lines (1-based line numbers in evidence)."""
    stats = ParseStats()
    records: list[SyscallRecord] = []
    pending: dict[int | None, _Pending] = {}
    exits: dict[int, str] = {}
    first_ts: float | None = None
    root_pid: int | None = None
    pidless: list[SyscallRecord] = []

    def unreturned(pid: int | None, item: _Pending) -> None:
        args = split_args(item.partial.rstrip(", ")) or []
        record = SyscallRecord(
            pid=pid or 0,
            ts=item.ts,
            syscall=item.name,
            args=args,
            retval=None,
            errno=None,
            line=item.line,
            raw=item.raw,
        )
        records.append(record)
        if pid is None:
            pidless.append(record)

    for line_no, raw_line in enumerate(lines, start=1):
        line = raw_line.rstrip("\r\n")
        if not line.strip():
            continue
        stats.lines += 1
        match = _LINE_RE.match(line)
        if match is None:
            stats.add_unparsed(line_no, line)
            continue
        pid = int(match.group("pid")) if match.group("pid") else None
        ts = float(match.group("ts"))
        body = match.group("body")
        if first_ts is None:
            first_ts = ts
        if root_pid is None and pid is not None:
            root_pid = pid

        if body.startswith("--- ") and body.endswith(" ---"):
            stats.ignored += 1
            continue
        if body.startswith("+++ ") and body.endswith(" +++"):
            stats.ignored += 1
            if pid is not None:
                exits[pid] = body[4:-4]
                item = pending.pop(pid, None)
                if item is not None:
                    unreturned(pid, item)
            continue

        resumed = _RESUMED_RE.match(body)
        if resumed is not None:
            item = pending.pop(pid, None)
            if item is None or item.name != resumed.group("name"):
                if item is not None:
                    pending[pid] = item
                stats.add_unparsed(line_no, line)
                continue
            split = _split_call(item.partial + resumed.group("rest"))
            if split is None:
                stats.add_unparsed(line_no, line)
                unreturned(pid, item)
                continue
            args, retval, annotation, errno = split
            stats.parsed += 1
            record = SyscallRecord(
                pid=pid or 0,
                ts=item.ts,
                syscall=item.name,
                args=args,
                retval=retval,
                errno=errno,
                line=item.line,
                raw=item.raw + RESUMED_JOIN + line,
                ret_annotation=annotation,
                resumed=True,
            )
            records.append(record)
            if pid is None:
                pidless.append(record)
            continue

        call = _CALL_RE.match(body)
        if call is None:
            stats.add_unparsed(line_no, line)
            continue
        name = call.group("name")
        rest = call.group("rest")
        if rest.endswith(UNFINISHED):
            previous = pending.pop(pid, None)
            if previous is not None:
                unreturned(pid, previous)
            pending[pid] = _Pending(name, rest[: -len(UNFINISHED)], line_no, ts, line)
            stats.parsed += 1
            continue
        split = _split_call(rest)
        if split is None:
            stats.add_unparsed(line_no, line)
            continue
        args, retval, annotation, errno = split
        stats.parsed += 1
        record = SyscallRecord(
            pid=pid or 0,
            ts=ts,
            syscall=name,
            args=args,
            retval=retval,
            errno=errno,
            line=line_no,
            raw=line,
            ret_annotation=annotation,
        )
        records.append(record)
        if pid is None:
            pidless.append(record)

    for pid, item in pending.items():
        unreturned(pid, item)

    if root_pid is None:
        root_pid = 0 if pidless else None
    for record in pidless:
        record.pid = root_pid or 0

    records.sort(key=lambda r: r.line)
    return ParseResult(records, stats, first_ts, root_pid, exits)


def parse_file(path: Path) -> ParseResult:
    """Parse a trace file. A missing file is an empty result (the caller decides it is an error)."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        logger.warning("cannot read trace %s: %s", path, exc)
        return ParseResult([], ParseStats(), None, None)
    return parse_lines(text.splitlines())


# ---------------------------------------------------------------------------------------------
# Argument decoding (P2.3)
# ---------------------------------------------------------------------------------------------

_SIMPLE_ESCAPES = {
    "n": "\n",
    "t": "\t",
    "r": "\r",
    "v": "\v",
    "f": "\f",
    "a": "\a",
    "b": "\b",
    "e": "\x1b",
    "\\": "\\",
    '"': '"',
    "'": "'",
    "?": "?",
}
_HEX = "0123456789abcdefABCDEF"
_OCT = "01234567"


@dataclass(frozen=True)
class CString:
    value: str
    truncated: bool


def decode_c_string(token: str) -> CString | None:
    """Decode a strace-quoted string (C escapes; ``"..."...`` marks truncation by ``-s``)."""
    token = token.strip()
    truncated = False
    if token.endswith('"...'):
        truncated = True
        token = token[:-3]
    if len(token) < 2 or token[0] != '"' or token[-1] != '"':
        return None
    body = token[1:-1]
    if "\\" not in body:
        return CString(body, truncated)
    out = bytearray()
    i = 0
    n = len(body)
    while i < n:
        char = body[i]
        if char != "\\":
            out += char.encode("utf-8")
            i += 1
            continue
        i += 1
        if i >= n:
            out += b"\\"
            break
        char = body[i]
        if char == "x":
            j = i + 1
            while j < n and j < i + 3 and body[j] in _HEX:
                j += 1
            if j == i + 1:
                out += b"\\x"
            else:
                out.append(int(body[i + 1 : j], 16))
            i = j
        elif char in _OCT:
            j = i
            while j < n and j < i + 3 and body[j] in _OCT:
                j += 1
            out.append(int(body[i:j], 8) & 0xFF)
            i = j
        elif char in _SIMPLE_ESCAPES:
            out += _SIMPLE_ESCAPES[char].encode("utf-8")
            i += 1
        else:
            out += ("\\" + char).encode("utf-8")
            i += 1
    return CString(out.decode("utf-8", errors="backslashreplace"), truncated)


def string_arg(token: str) -> str | None:
    decoded = decode_c_string(token)
    return decoded.value if decoded is not None else None


def parse_string_array(token: str) -> list[str] | None:
    """``["node", "x", ...]`` -> list of strings. ``None`` if strace printed an address instead."""
    token = token.strip()
    if not (token.startswith("[") and token.endswith("]")):
        return None
    inner = split_args(token[1:-1])
    if inner is None:
        return None
    values: list[str] = []
    for item in inner:
        if item == "..." or not item:
            continue
        decoded = decode_c_string(item)
        if decoded is not None:
            values.append(decoded.value)
    return values


_ANNOTATED_RE = re.compile(r"^(?P<base>[^<]*)<(?P<note>.*)>$")


def split_annotation(token: str) -> tuple[str, str | None]:
    """``3</etc/passwd>`` -> ("3", "/etc/passwd"); ``AT_FDCWD`` -> ("AT_FDCWD", None)."""
    match = _ANNOTATED_RE.match(token.strip())
    if match is None:
        return token.strip(), None
    return match.group("base"), match.group("note")


def parse_flags(token: str) -> list[str]:
    token = token.strip()
    if token.startswith("{"):
        match = re.search(r"flags=([A-Z0-9_|]+)", token)
        token = match.group(1) if match else ""
    return [flag for flag in token.split("|") if flag]


@dataclass(frozen=True)
class OpenCall:
    path: str
    flags: list[str]
    dir_path: str | None
    created: bool


def decode_open(record: SyscallRecord) -> OpenCall | None:
    """open/openat/openat2/creat -> requested path, flags and the directory of a relative path."""
    args = record.args
    name = record.syscall
    try:
        if name in ("openat", "openat2"):
            _, dir_path = split_annotation(args[0])
            path = string_arg(args[1])
            flags = parse_flags(args[2])
        elif name == "open":
            dir_path = None
            path = string_arg(args[0])
            flags = parse_flags(args[1])
        elif name == "creat":
            dir_path = None
            path = string_arg(args[0])
            flags = ["O_CREAT", "O_WRONLY", "O_TRUNC"]
        else:
            return None
    except IndexError:
        return None
    if path is None:
        return None
    return OpenCall(path, flags, dir_path, created=name == "creat" or "O_CREAT" in flags)


@dataclass(frozen=True)
class ExecCall:
    path: str
    argv: list[str]
    envp_count: int | None


_VARS_RE = re.compile(r"/\* (\d+) vars? \*/")


def decode_exec(record: SyscallRecord) -> ExecCall | None:
    args = record.args
    try:
        if record.syscall == "execve":
            path = string_arg(args[0])
            argv_token, envp_token = args[1], args[2]
        elif record.syscall == "execveat":
            _, dir_path = split_annotation(args[0])
            path = string_arg(args[1])
            argv_token, envp_token = args[2], args[3]
            if path is not None and not path.startswith("/") and dir_path:
                path = dir_path if not path else f"{dir_path.rstrip('/')}/{path}"
        else:
            return None
    except IndexError:
        return None
    if path is None:
        return None
    argv = parse_string_array(argv_token) or []
    envp_count: int | None = None
    vars_match = _VARS_RE.search(envp_token)
    if vars_match:
        envp_count = int(vars_match.group(1))
    else:
        envp = parse_string_array(envp_token)
        envp_count = len(envp) if envp is not None else None
    return ExecCall(path, argv, envp_count)


@dataclass(frozen=True)
class SockAddr:
    family: str
    address: str | None = None
    port: int | None = None
    path: str | None = None


_FAMILY_RE = re.compile(r"sa_family=(AF_[A-Z0-9_]+)")
_SIN_PORT_RE = re.compile(r"sin6?_port=htons\((\d+)\)")
_SIN_ADDR_RE = re.compile(r'sin_addr=inet_addr\("([^"]*)"\)')
_SIN6_ADDR_RE = re.compile(r'inet_pton\(AF_INET6,\s*"([^"]*)"')
_SUN_PATH_RE = re.compile(r'sun_path=(@?)("(?:[^"\\]|\\.)*"(?:\.\.\.)?)')
_NL_PID_RE = re.compile(r"nl_pid=(\d+)")
_MSG_NAME_RE = re.compile(r"msg_name=(\{[^{}]*\})")


def parse_sockaddr(token: str) -> SockAddr | None:
    family_match = _FAMILY_RE.search(token)
    if family_match is None:
        return None
    family = family_match.group(1)
    if family in ("AF_INET", "AF_INET6"):
        port_match = _SIN_PORT_RE.search(token)
        addr_re = _SIN_ADDR_RE if family == "AF_INET" else _SIN6_ADDR_RE
        addr_match = addr_re.search(token)
        return SockAddr(
            family,
            address=addr_match.group(1) if addr_match else None,
            port=int(port_match.group(1)) if port_match else None,
        )
    if family == "AF_UNIX":
        path_match = _SUN_PATH_RE.search(token)
        path = None
        if path_match:
            path = path_match.group(1) + (string_arg(path_match.group(2)) or "")
        return SockAddr(family, path=path)
    if family == "AF_NETLINK":
        pid_match = _NL_PID_RE.search(token)
        return SockAddr(family, address=pid_match.group(1) if pid_match else None)
    return SockAddr(family)


@dataclass(frozen=True)
class NetCall:
    sockaddr: SockAddr
    protocol: str


_PROTOCOLS = {"TCP": "tcp", "TCPv6": "tcp", "UDP": "udp", "UDPv6": "udp"}


def socket_protocol(fd_token: str) -> str:
    _, note = split_annotation(fd_token)
    if not note:
        return "unknown"
    return _PROTOCOLS.get(note.split(":", 1)[0], "unknown")


def decode_net(record: SyscallRecord) -> NetCall | None:
    """connect/sendto/sendmsg -> destination address. ``None`` when the call carries none."""
    args = record.args
    try:
        if record.syscall == "connect":
            sockaddr = parse_sockaddr(args[1])
        elif record.syscall == "sendto":
            sockaddr = parse_sockaddr(args[4])
        elif record.syscall == "sendmsg":
            name_match = _MSG_NAME_RE.search(args[1])
            sockaddr = parse_sockaddr(name_match.group(1)) if name_match else None
        else:
            return None
    except IndexError:
        return None
    if sockaddr is None:
        return None
    return NetCall(sockaddr, socket_protocol(args[0]))


@dataclass(frozen=True)
class SpawnCall:
    child: int
    thread: bool


def decode_spawn(record: SyscallRecord) -> SpawnCall | None:
    """clone/clone3/fork/vfork -> child pid (return value) and whether it is a thread."""
    if record.syscall not in ("clone", "clone3", "fork", "vfork"):
        return None
    child = record.ret_int()
    if child is None or child <= 0:
        return None
    thread = False
    if record.syscall in ("clone", "clone3"):
        joined = ", ".join(record.args)
        flags_match = re.search(r"flags=([A-Z0-9_|]+)", joined)
        thread = bool(flags_match) and "CLONE_THREAD" in flags_match.group(1).split("|")
    return SpawnCall(child, thread)
