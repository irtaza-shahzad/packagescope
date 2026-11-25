#!/bin/sh
# PackageScope sandbox harness (contract: docs/architecture/SANDBOX-SPEC.md section 4).
# POSIX sh, LF line endings. No `set -e`: a failing phase must be recorded, not abort the run.
set -u

OUT=/out
PROJECT=/sandbox/project
TRACE_DIR=/tmp/packagescope-trace
SYSCALLS=execve,execveat,open,openat,openat2,creat,connect,sendto,sendmsg,clone,clone3,fork,vfork
PS_PHASES="${PS_PHASES:-install,use}"
PS_INSTALL_TIMEOUT="${PS_INSTALL_TIMEOUT:-90}"
PS_USE_TIMEOUT="${PS_USE_TIMEOUT:-30}"

ulimit -f 409600

log_phase() {
    echo "$1 $(date +%s.%N)" >> "$OUT/phases.log"
}

wants_phase() {
    case ",$PS_PHASES," in
        *",$1,"*) return 0 ;;
        *) return 1 ;;
    esac
}

# The canary arrives as the first line of stdin so it never appears in any process environment
# (/proc/<pid>/environ of the init process would otherwise expose it to package code).
plant_canaries() {
    canary=""
    IFS= read -r canary || true
    # Text-mode stdin on Windows hosts turns "\n" into "\r\n"; the stray CR must not reach the files.
    canary=$(printf '%s' "$canary" | tr -d '\r')
    if [ -z "$canary" ]; then
        log_phase "canary_missing"
    fi
    mkdir -p "$HOME/.aws" "$HOME/.ssh"
    chmod 700 "$HOME/.aws" "$HOME/.ssh"
    printf '[default]\naws_access_key_id = AKIAPACKAGESCOPEFAKE0\naws_secret_access_key = %s\n' \
        "$canary" > "$HOME/.aws/credentials"
    printf -- '-----BEGIN OPENSSH PRIVATE KEY-----\n%s\n-----END OPENSSH PRIVATE KEY-----\n' \
        "$canary" > "$HOME/.ssh/id_rsa"
    chmod 600 "$HOME/.aws/credentials" "$HOME/.ssh/id_rsa"
    unset canary
}

# run_traced <phase> <timeout-seconds> <command...>
# The trace is written inside the container and copied to /out afterwards: strace writes one
# line at a time and the /out bind mount on Docker Desktop makes that ~4x slower (ADR-0001).
run_traced() {
    phase=$1
    limit=$2
    shift 2
    log_phase "${phase}_start"
    timeout -k 5 "$limit" \
        strace -f --seccomp-bpf -ttt -s 256 -yy -o "$TRACE_DIR/$phase.trace" \
        -e trace="$SYSCALLS" "$@" \
        < /dev/null > "$OUT/$phase.stdout.log" 2> "$OUT/$phase.stderr.log"
    rc=$?
    echo "$rc" > "$OUT/$phase.exit"
    log_phase "${phase}_end"
    cp "$TRACE_DIR/$phase.trace" "$OUT/$phase.trace" 2> /dev/null || log_phase "${phase}_trace_missing"
    return "$rc"
}

plant_canaries
unset PACKAGESCOPE_CANARY 2> /dev/null || true
mkdir -p "$TRACE_DIR"

cd "$PROJECT" || exit 1
printf '{"name":"ps-sandbox-project","version":"0.0.0","private":true}\n' > package.json

log_phase "harness_start"

install_rc=0
if wants_phase install; then
    run_traced install "$PS_INSTALL_TIMEOUT" \
        npm install --offline --no-audit --no-fund /input/package.tgz
    install_rc=$?
fi

if wants_phase use; then
    if [ "$install_rc" -ne 0 ]; then
        log_phase "use_skipped_install_failed"
    elif [ ! -f /input/usage.js ]; then
        log_phase "use_skipped_no_usage_script"
    else
        cp /input/usage.js "$PROJECT/usage.js"
        run_traced use "$PS_USE_TIMEOUT" node usage.js
    fi
fi

log_phase "harness_end"
exit 0
