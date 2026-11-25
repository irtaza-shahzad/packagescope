"""Parser throughput (Phase 2)."""

from __future__ import annotations

import time

from packagescope.trace import parser

TEMPLATES = (
    '{pid}    {ts:.6f} openat(AT_FDCWD</sandbox/project>, "/usr/local/lib/node_modules/npm/lib/'
    'file{i}.js", O_RDONLY|O_CLOEXEC) = 21</usr/local/lib/node_modules/npm/lib/file{i}.js>',
    '{pid}    {ts:.6f} openat(AT_FDCWD</sandbox/project>, "/tmp/missing{i}", O_RDONLY|O_CLOEXEC'
    ") = -1 ENOENT (No such file or directory)",
    "{pid}    {ts:.6f} clone(child_stack=0x7f, flags=CLONE_VM|CLONE_FS|CLONE_FILES|CLONE_SIGHAND|"
    "CLONE_THREAD|CLONE_SYSVSEM|CLONE_SETTLS|CLONE_PARENT_SETTID|CLONE_CHILD_CLEARTID, "
    "parent_tid=[{i}], tls=0x7f, child_tidptr=0x7f) = {i}",
    "{pid}    {ts:.6f} connect(18<TCP:[{i}]>, {{sa_family=AF_INET, sin_port=htons(80), "
    'sin_addr=inet_addr("203.0.113.10")}}, 16) = -1 ENETUNREACH (Network is unreachable)',
    '{pid}    {ts:.6f} execve("/usr/local/bin/node", ["node", "/usr/local/bin/npm", "install"], '
    "0x7fffaabd6958 /* 16 vars */) = 0",
)


def synthetic_trace(n_lines: int) -> list[str]:
    lines: list[str] = []
    ts = 1795584606.0
    for i in range(n_lines):
        ts += 0.0001
        lines.append(TEMPLATES[i % len(TEMPLATES)].format(pid=19 + i % 7, ts=ts, i=i + 100))
    return lines


def test_twenty_thousand_lines_parse_in_under_three_seconds():
    """T-P2-11"""
    lines = synthetic_trace(20_000)
    started = time.perf_counter()
    result = parser.parse_lines(lines)
    elapsed = time.perf_counter() - started
    assert result.stats.lines == 20_000
    assert result.stats.unparsed == 0
    assert elapsed < 3.0, f"parsing took {elapsed:.2f} s"
