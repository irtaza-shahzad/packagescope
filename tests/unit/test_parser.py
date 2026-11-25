"""strace line parser and argument decoders (Phase 2, P2.2/P2.3)."""

from __future__ import annotations

from packagescope.trace import parser

OPENAT_CREDS = (
    "30    1795584370.636236 openat(AT_FDCWD</sandbox/project/node_modules/datefmt-demo>, "
    '"/home/sandbox/.aws/credentials", O_RDONLY|O_CLOEXEC) = 17</home/sandbox/.aws/credentials>'
)


def test_normal_openat_line_yields_syscall_args_retval_pid_ts():
    """T-P2-01"""
    result = parser.parse_lines([OPENAT_CREDS])
    assert result.stats.to_dict()["parsed"] == 1
    (record,) = result.records
    assert record.pid == 30
    assert record.ts == 1795584370.636236
    assert record.syscall == "openat"
    assert record.args == [
        "AT_FDCWD</sandbox/project/node_modules/datefmt-demo>",
        '"/home/sandbox/.aws/credentials"',
        "O_RDONLY|O_CLOEXEC",
    ]
    assert record.retval == "17"
    assert record.ret_annotation == "/home/sandbox/.aws/credentials"
    assert record.errno is None
    assert record.line == 1
    assert record.raw == OPENAT_CREDS
    call = parser.decode_open(record)
    assert call is not None
    assert call.path == "/home/sandbox/.aws/credentials"
    assert call.flags == ["O_RDONLY", "O_CLOEXEC"]
    assert call.dir_path == "/sandbox/project/node_modules/datefmt-demo"
    assert call.created is False


def test_unfinished_and_resumed_pair_merges_with_evidence_on_start_line():
    """T-P2-02"""
    start = (
        '19    1795584606.533804 openat(AT_FDCWD</sandbox/project>, "/tmp/x", '
        "O_RDONLY|O_CLOEXEC <unfinished ...>"
    )
    other = '20    1795584606.540000 openat(AT_FDCWD, "/etc/hosts", O_RDONLY) = 5</etc/hosts>'
    resumed = (
        "19    1795584606.568412 <... openat resumed>) = -1 ENOENT (No such file or directory)"
    )
    result = parser.parse_lines([start, other, resumed])
    assert result.stats.parsed == 3
    assert result.stats.unparsed == 0
    merged, plain = result.records
    assert plain.pid == 20 and plain.line == 2
    assert merged.pid == 19
    assert merged.line == 1
    assert merged.ts == 1795584606.533804
    assert merged.resumed is True
    assert merged.args == ["AT_FDCWD</sandbox/project>", '"/tmp/x"', "O_RDONLY|O_CLOEXEC"]
    assert merged.retval == "-1"
    assert merged.errno == "ENOENT"
    assert merged.raw == start + " ... " + resumed


def test_resumed_call_with_output_arguments_after_the_split():
    """T-P2-02"""
    lines = [
        "31 1.000000 clone(child_stack=NULL, flags=CLONE_CHILD_CLEARTID|SIGCHLD <unfinished ...>",
        "31 1.000500 <... clone resumed>, child_tidptr=0x7f) = 32",
    ]
    (record,) = parser.parse_lines(lines).records
    assert record.args == [
        "child_stack=NULL",
        "flags=CLONE_CHILD_CLEARTID|SIGCHLD",
        "child_tidptr=0x7f",
    ]
    assert parser.decode_spawn(record) == parser.SpawnCall(child=32, thread=False)


def test_signal_and_exit_lines_are_counted_as_ignored_not_unparsed():
    """T-P2-03"""
    lines = [
        "32    1795584611.923328 --- SIGCHLD {si_signo=SIGCHLD, si_code=CLD_EXITED, si_pid=39} ---",
        "39    1795584611.922000 +++ exited with 0 +++",
        "40    1795584611.990000 +++ killed by SIGKILL +++",
    ]
    result = parser.parse_lines(lines)
    assert result.records == []
    assert result.stats.ignored == 3
    assert result.stats.unparsed == 0
    assert result.exits == {39: "exited with 0", 40: "killed by SIGKILL"}


def test_truncated_last_line_is_unparsed_and_does_not_raise():
    """T-P2-04"""
    lines = [OPENAT_CREDS, '30    1795584370.700000 openat(AT_FDCWD, "/home/sandbox/.ss']
    result = parser.parse_lines(lines)
    assert len(result.records) == 1
    assert result.stats.unparsed == 1
    assert result.stats.lines == 2
    assert result.stats.unparsed_ratio == 0.5
    assert result.stats.unparsed_samples[0].startswith("2: ")


def test_garbage_and_orphan_resumed_lines_are_unparsed():
    """T-P2-04"""
    lines = [
        "not a trace line at all",
        "19 1.0 <... openat resumed>) = 3",
        '19 1.0 openat(AT_FDCWD, "/x", O_RDONLY) = notanumber',
        "",
    ]
    result = parser.parse_lines(lines)
    assert result.records == []
    assert result.stats.lines == 3
    assert result.stats.unparsed == 3


def test_call_still_pending_at_end_of_trace_becomes_unreturned_record():
    """T-P2-04"""
    lines = ['31    1.0 openat(AT_FDCWD, "/home/sandbox/.ssh/id_rsa", O_RDONLY <unfinished ...>']
    (record,) = parser.parse_lines(lines).records
    assert record.retval is None
    assert record.returned is False
    assert parser.decode_open(record).path == "/home/sandbox/.ssh/id_rsa"


def test_pending_call_closed_by_process_exit():
    """T-P2-04"""
    lines = [
        '31    1.0 execve("/usr/bin/x", ["x"], 0x1 /* 3 vars */ <unfinished ...>',
        "31    1.1 +++ killed by SIGKILL +++",
    ]
    result = parser.parse_lines(lines)
    (record,) = result.records
    assert record.syscall == "execve"
    assert record.retval is None
    assert result.stats.ignored == 1


def test_line_without_pid_is_attributed_to_root_pid():
    """T-P2-04"""
    lines = [
        '1795584606.206372 execve("/usr/local/bin/npm", ["npm"], 0x7ff /* 16 vars */) = 0',
        '19    1795584606.208459 openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY) = 3',
    ]
    result = parser.parse_lines(lines)
    assert result.root_pid == 19
    assert [r.pid for r in result.records] == [19, 19]
    assert result.first_ts == 1795584606.206372


def test_escaped_strings_and_truncation_marker_decode():
    """T-P2-05"""
    assert parser.decode_c_string(r'"say \"hi\""').value == 'say "hi"'
    assert parser.decode_c_string(r'"C:\\dir"').value == "C:\\dir"
    assert parser.decode_c_string(r'"\x41\x42C"').value == "ABC"
    assert parser.decode_c_string(r'"\101\0"').value == "A\x00"
    assert parser.decode_c_string(r'"caf\303\251"').value == "café"
    assert parser.decode_c_string(r'"a\nb\tc"').value == "a\nb\tc"
    truncated = parser.decode_c_string('"aaaa"...')
    assert truncated == parser.CString("aaaa", True)
    assert parser.decode_c_string("0x7ffd") is None


def test_escaped_quote_and_comma_inside_string_do_not_split_args():
    """T-P2-05"""
    line = r'7 1.0 openat(AT_FDCWD, "/tmp/a\", b) = 3", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 4'
    (record,) = parser.parse_lines([line]).records
    assert len(record.args) == 4
    call = parser.decode_open(record)
    assert call.path == '/tmp/a", b) = 3'
    assert call.created is True
    assert record.retval == "4"


def test_execve_argv_array_and_envp_count():
    """T-P2-05"""
    line = (
        '32    1795584611.823725 execve("/usr/local/bin/node", ["node", "lib/setup.js", ...], '
        "0x5a526864bdb8 /* 48 vars */) = 0"
    )
    (record,) = parser.parse_lines([line]).records
    call = parser.decode_exec(record)
    assert call == parser.ExecCall("/usr/local/bin/node", ["node", "lib/setup.js"], 48)


def test_execveat_relative_to_directory_annotation():
    """T-P2-05"""
    line = '5 1.0 execveat(3</usr/bin>, "env", ["env"], ["A=1", "B=2"], 0) = 0'
    (record,) = parser.parse_lines([line]).records
    assert parser.decode_exec(record) == parser.ExecCall("/usr/bin/env", ["env"], 2)


def test_sockaddr_inet_and_errno_enetunreach():
    """T-P2-06"""
    line = (
        "32    1795584611.935575 connect(18<TCP:[69918]>, {sa_family=AF_INET, sin_port=htons(80), "
        'sin_addr=inet_addr("203.0.113.10")}, 16) = -1 ENETUNREACH (Network is unreachable)'
    )
    (record,) = parser.parse_lines([line]).records
    assert record.retval == "-1"
    assert record.errno == "ENETUNREACH"
    net = parser.decode_net(record)
    assert net == parser.NetCall(parser.SockAddr("AF_INET", "203.0.113.10", 80), "tcp")


def test_sockaddr_inet_einprogress():
    """T-P2-06"""
    line = (
        "32    1.0 connect(18<TCP:[69919]>, {sa_family=AF_INET, sin_port=htons(8080), "
        'sin_addr=inet_addr("172.22.0.2")}, 16) = -1 EINPROGRESS (Operation now in progress)'
    )
    (record,) = parser.parse_lines([line]).records
    assert record.errno == "EINPROGRESS"
    assert parser.decode_net(record).sockaddr.port == 8080


def test_sockaddr_inet6():
    """T-P2-06"""
    line = (
        "9 1.0 connect(20<TCPv6:[1]>, {sa_family=AF_INET6, sin6_port=htons(443), "
        'sin6_flowinfo=htonl(0), inet_pton(AF_INET6, "2001:db8::1", &sin6_addr), '
        "sin6_scope_id=0}, 28) = 0"
    )
    (record,) = parser.parse_lines([line]).records
    net = parser.decode_net(record)
    assert net == parser.NetCall(parser.SockAddr("AF_INET6", "2001:db8::1", 443), "tcp")


def test_sockaddr_unix_and_netlink_are_recognised():
    """T-P2-06"""
    unix_line = (
        "40    1.0 connect(18<UNIX-STREAM:[67498]>, {sa_family=AF_UNIX, "
        'sun_path="/var/run/nscd/socket"}, 110) = -1 ENOENT (No such file or directory)'
    )
    netlink_line = (
        "19    1.0 sendto(17<NETLINK:[ROUTE:19]>, [{nlmsg_len=20, nlmsg_type=RTM_GETLINK}, "
        "{ifi_family=AF_UNSPEC, ...}], 20, 0, {sa_family=AF_NETLINK, nl_pid=0, "
        "nl_groups=00000000}, 12) = 20"
    )
    unix_rec, netlink_rec = parser.parse_lines([unix_line, netlink_line]).records
    unix = parser.decode_net(unix_rec)
    assert unix.sockaddr == parser.SockAddr("AF_UNIX", path="/var/run/nscd/socket")
    assert unix.protocol == "unknown"
    assert parser.decode_net(netlink_rec).sockaddr.family == "AF_NETLINK"


def test_sendto_without_address_and_sendmsg_with_msg_name():
    """T-P2-06"""
    no_addr = (
        '40    1.0 sendto(18<UDP:[127.0.0.1:59982->127.0.0.11:53]>, "\\336g\\1\\0", 27, '
        "MSG_NOSIGNAL, NULL, 0) = 27"
    )
    msg = (
        "41 1.0 sendmsg(19<UDP:[1]>, {msg_name={sa_family=AF_INET, sin_port=htons(53), "
        'sin_addr=inet_addr("8.8.8.8")}, msg_namelen=16, msg_iov=[{iov_base="x", iov_len=1}], '
        "msg_iovlen=1, msg_controllen=0, msg_flags=0}, 0) = 1"
    )
    no_addr_rec, msg_rec = parser.parse_lines([no_addr, msg]).records
    assert no_addr_rec.args[0] == "18<UDP:[127.0.0.1:59982->127.0.0.11:53]>"
    assert parser.decode_net(no_addr_rec) is None
    net = parser.decode_net(msg_rec)
    assert net == parser.NetCall(parser.SockAddr("AF_INET", "8.8.8.8", 53), "udp")


def test_clone_thread_flag_and_fork_vfork_children():
    """T-P2-06"""
    lines = [
        "19 1.0 clone(child_stack=0x7f, flags=CLONE_VM|CLONE_FS|CLONE_THREAD|CLONE_SYSVSEM, "
        "parent_tid=[20], tls=0x7f, child_tidptr=0x7f) = 20",
        "19 1.1 clone3({flags=CLONE_VM|CLONE_THREAD, exit_signal=0, stack=0x7f}, 88) = 21",
        "19 1.2 fork() = 22",
        "19 1.3 vfork() = 23",
        "19 1.4 clone(child_stack=NULL, flags=SIGCHLD) = -1 EAGAIN (Resource unavailable)",
    ]
    spawns = [parser.decode_spawn(r) for r in parser.parse_lines(lines).records]
    assert spawns == [
        parser.SpawnCall(20, True),
        parser.SpawnCall(21, True),
        parser.SpawnCall(22, False),
        parser.SpawnCall(23, False),
        None,
    ]


def test_open_creat_and_openat2_decoding():
    """T-P2-06"""
    lines = [
        '3 1.0 creat("/tmp/new", 0644) = 4</tmp/new>',
        '3 1.1 openat2(AT_FDCWD, "/etc/passwd", {flags=O_RDONLY|O_CLOEXEC, resolve=0}, 24) = 5',
        '3 1.2 open("relative.txt", O_WRONLY|O_APPEND) = 6',
    ]
    creat, openat2, opened = (parser.decode_open(r) for r in parser.parse_lines(lines).records)
    assert creat.created and creat.path == "/tmp/new"
    assert openat2.flags == ["O_RDONLY", "O_CLOEXEC"] and openat2.dir_path is None
    assert opened.path == "relative.txt" and opened.flags == ["O_WRONLY", "O_APPEND"]


def test_unavailable_return_value():
    """T-P2-04"""
    line = '32 1.0 execve("/usr/bin/x", ["x"], 0x1 /* 1 var */) = ? <unavailable>'
    (record,) = parser.parse_lines([line]).records
    assert record.retval == "?"
    assert record.ret_int() is None
    assert parser.decode_exec(record).envp_count == 1


def test_split_args_rejects_unbalanced_brackets():
    """T-P2-04"""
    assert parser.split_args("[1, 2") is None
    assert parser.split_args("1, 2]") is None
    assert parser.split_args("") == []
