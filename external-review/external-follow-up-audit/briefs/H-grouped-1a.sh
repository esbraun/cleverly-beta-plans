#!/bin/bash
# Sourced only from the reviewed short.sh arm. No automatic recovery.
(
set -euo pipefail
umask 077
set -C
[[ $# == 3 && $job == scale-grouped-1a-a && $2 =~ ^[0-9a-f]{40}$ && $3 == 6600 ]] || exit 64
export GROUP_REV=$2 PYTHONHASHSEED=0
limit=$3
worker="runs/H-grouped-1a/$job"
reader=probes/H2/grouped_read.py
mkdir -p runs/H-grouped-1a
mkdir "$worker"
pid=
phase=prepare
key=none

pack() {
    local name=$1
    shift
    test ! -e "$HOME/$name.tgz" || return 65
    timeout -k 2 5 tar czf "$HOME/$name.tgz" "$@" || return 66
    (cd "$HOME" && sha256sum "$name.tgz" > "$name.sha256" &&
        sha256sum -c "$name.sha256" &&
        timeout -k 2 30 gcloud storage cp "$name.tgz" "$name.sha256" "$dest/$name/" \
            --if-generation-match=0) || return 67
    echo "verified-upload $name"
}
pins() {
    test "$(git rev-parse HEAD)" = "$GROUP_REV"
    git diff --quiet HEAD --
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    test -z "$(git -C "$root" status --porcelain)"
}
stop_cell() {
    if [[ -n $pid ]]; then
        kill -TERM "$pid" 2>/dev/null || true
        for _ in {1..8}; do kill -0 "$pid" 2>/dev/null || break; sleep 1; done
        kill -KILL "$pid" 2>/dev/null || true
        wait "$pid" || true
        pid=
    fi
}
finish() {
    local rc=$?
    trap - EXIT INT TERM
    stop_cell
    printf 'phase=%s key=%s status=%s seconds=%s\n' "$phase" "$key" "$rc" "$SECONDS" > "$worker/exit"
    if ((rc)); then
        pack exit "$worker" || exit 67
    else
        pack exit "$worker/exit" || exit 67
    fi
    exit "$rc"
}
trap finish EXIT
trap 'exit 143' TERM INT
timeout -k 3 150 "$py" -B "$reader" prepare "$worker" > "$worker/prepare" 2> "$worker/prepare.stderr"
test ! -s "$worker/prepare.stderr"
pack prepare "$worker/prepare" "$worker/prepare.stderr"
order=$("$py" -B -c 'import json,sys; print(" ".join(json.load(open(sys.argv[1]))["order"]))' "$worker/prepare")
read -ra keys <<< "$order"
test "${#keys[@]}" = 6
for key in "${keys[@]}"; do
    phase=preflight
    pins
    file="$worker/$key"
    ((SECONDS + 3500 <= limit)) || exit 75
    timeout -k 3 10 "$py" -B "$reader" gate "$worker" "$key" > "$file.gate" 2> "$file.gate.stderr"
    pack "gate-$key" "$file.gate" "$file.gate.stderr"
    test ! -s "$file.gate.stderr"
    grep -q '"decision":"start"' "$file.gate" || exit 75
    phase=admitted
    pins
    if ((SECONDS + 3500 > limit)); then
        printf 'unstarted %s %s\n' "$key" "$SECONDS" > "$file.nostart"
        pack "nostart-$key" "$file.nostart"
        exit 75
    fi
    phase=work
    printf '%s %s\n' "$key" "$SECONDS" > "$file.started"
    started=$SECONDS
    "$py" -B -u probes/H2/grouped_cell.py "$key" </dev/null > "$file.jsonl" 2> "$file.stderr" &
    pid=$!
    saved=$started
    rc=0
    while kill -0 "$pid" 2>/dev/null; do
        if ((SECONDS - started >= 3310)); then rc=124; stop_cell; break; fi
        if ((SECONDS - saved >= 1600)); then
            saved=$SECONDS
            snap="$file.inflight-$saved"
            cp "$file.jsonl" "$snap"
            pack "inflight-$key-$saved" "$snap" "$file.started"
        fi
        sleep 1
    done
    if [[ -n $pid ]]; then wait "$pid" || rc=$?; pid=; fi
    phase=receipt
    echo "$rc" > "$file.status"
    pack "cell-$key" "$file.started" "$file.jsonl" "$file.stderr" "$file.status"
    ((rc == 0)) || exit "$rc"
    test ! -s "$file.stderr"
    phase=verification
    pins
    timeout -k 3 30 "$py" -B "$reader" verify "$worker" "$key" \
        > "$file.receipt" 2> "$file.verify.stderr"
    test ! -s "$file.verify.stderr"
    pack "verified-$key" "$file.receipt" "$file.verify.stderr"
done
phase=read
((SECONDS + 180 <= limit)) || exit 75
pins
timeout -k 3 90 "$py" -B "$reader" read "$worker" > "$worker/read" 2> "$worker/read.stderr"
test ! -s "$worker/read.stderr"
pack read "$worker/read" "$worker/read.stderr"
phase=done
)
