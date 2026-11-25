"""Process attribution (Phase 2, P2.4)."""

from __future__ import annotations

from packagescope.trace import parser
from packagescope.trace.process_tree import ProcessTree

CHAIN = [
    '19 1.000 execve("/usr/local/bin/npm", ["npm", "install"], 0x1 /* 16 vars */) = 0',
    '19 1.001 execve("/usr/local/sbin/node", ["node", "/usr/local/bin/npm"], 0x1 /* 16 vars */)'
    " = -1 ENOENT (No such file or directory)",
    '19 1.002 execve("/usr/local/bin/node", ["node", "/usr/local/bin/npm"], 0x1 /* 16 vars */)'
    " = 0",
    "19 1.010 clone(child_stack=0x7f, flags=CLONE_VM|CLONE_FS|CLONE_FILES|CLONE_SIGHAND|"
    "CLONE_THREAD|CLONE_SYSVSEM, parent_tid=[20], tls=0x7f, child_tidptr=0x7f) = 20",
    '20 1.011 openat(AT_FDCWD</sandbox/project>, "/usr/lib/libc.so", O_RDONLY) = 3',
    "19 1.020 clone(child_stack=NULL, flags=CLONE_CHILD_CLEARTID|CLONE_CHILD_SETTID|SIGCHLD, "
    "child_tidptr=0x7f) = 31",
    '31 1.021 execve("/usr/bin/sh", ["sh", "-c", "node lib/setup.js"], 0x1 /* 48 vars */) = 0',
    "31 1.022 vfork( <unfinished ...>",
    '32 1.023 execve("/usr/local/bin/node", ["node", "lib/setup.js"], 0x1 /* 48 vars */) = 0',
    '32 1.024 openat(AT_FDCWD</sandbox/project/node_modules/x>, "/home/sandbox/.aws/credentials",'
    " O_RDONLY|O_CLOEXEC) = 17</home/sandbox/.aws/credentials>",
    "31 1.030 <... vfork resumed>) = 32",
]


def replay(lines: list[str]) -> tuple[ProcessTree, dict[int, object]]:
    records = parser.parse_lines(lines).records
    tree = ProcessTree(records)
    seen = {}
    for record in records:
        seen[record.line] = (tree.info(record.pid), tree.tgid(record.pid))
        tree.apply(record)
    return tree, seen


def test_grandchild_event_is_attributed_to_node_lib_setup_js():
    """T-P2-07"""
    tree, seen = replay(CHAIN)
    info, tgid = seen[10]
    assert info.exe == "/usr/local/bin/node"
    assert info.argv == ["node", "lib/setup.js"]
    assert info.pid == 32 and tgid == 32
    assert tree.parent[32] == 31
    assert tree.parent[31] == 19
    assert tree.root == 19


def test_thread_shares_tgid_and_program_of_its_process():
    """T-P2-07"""
    _, seen = replay(CHAIN)
    info, tgid = seen[5]
    assert tgid == 19
    assert info.pid == 20
    assert info.argv == ["node", "/usr/local/bin/npm"]


def test_exec_event_sees_the_launching_program_and_failed_exec_changes_nothing():
    """T-P2-07"""
    _, seen = replay(CHAIN)
    assert seen[1][0].exe is None
    assert seen[1][0].display() == "pid 19"
    assert seen[3][0].argv == ["npm", "install"]
    sh_launch, _ = seen[9]
    assert sh_launch.argv == ["sh", "-c", "node lib/setup.js"]


def test_child_forked_after_exec_inherits_program_until_its_own_exec():
    """T-P2-07"""
    lines = [
        '7 1.0 execve("/usr/local/bin/node", ["node", "app.js"], 0x1 /* 1 var */) = 0',
        "7 1.1 fork() = 8",
        '8 1.2 openat(AT_FDCWD, "/etc/passwd", O_RDONLY) = 3',
    ]
    tree, seen = replay(lines)
    assert seen[3][0].argv == ["node", "app.js"]
    assert seen[3][1] == 8
    assert tree.parent[8] == 7


def test_unknown_pid_becomes_its_own_group():
    """T-P2-07"""
    tree = ProcessTree()
    info = tree.info(99)
    assert info.exe is None and info.argv == []
    assert tree.tgid(99) == 99
    assert tree.root == 99
