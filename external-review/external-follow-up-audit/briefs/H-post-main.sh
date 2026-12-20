#!/bin/bash
# Source from the existing main arm in short.sh only.
(
set -euo pipefail
umask 077
[[ $job =~ ^scale-post-main-[a-z0-9-]+$ && $2 =~ ^[0-9a-f]{40}$ ]] || exit 64
[[ $3 =~ ^[1-9][0-9]*$ && $4 =~ ^[a-z0-9-]+$ ]] || exit 64
limit=$3
((limit <= 43200 && limit >= 600)) || exit 64
mode=$5
[[ $job == "scale-post-main-$mode" ]] || exit 64
case "$mode:$#" in
    check:5|inventory:5|price:7) ;;
    run:9)
        [[ $8 =~ ^[0-9a-f]{64}$ && $9 =~ ^([1-9]|1[012])$ ]] || exit 64
        ((limit <= $9 * 3600 && limit >= 3500)) || exit 64
        export MAIN_PRICE=$8 ;;
    *) exit 64 ;;
esac
export MAIN_REV=$2 PYTHONHASHSEED=0
worker="runs/H-post-main/$job-$4"
driver=probes/H2/post_main.py
mkdir -p runs/H-post-main
mkdir "$worker"
mkdir "$worker"/{decisions,nostart,logs,inflight}
phase=setup
label=none
pid=
transfer() {
    timeout -k 3 40 gcloud storage cp "$1.tgz" "$1.sha256" \
        "$dest/$1/" --if-generation-match=0
}
hpack() {
    local name=$1 archive="$HOME/$1.tgz"
    shift
    test ! -e "$archive" && test ! -e "$HOME/$name.sha256" || return 65
    timeout -k 2 10 tar czf "$archive" "$@" || return 66
    (cd "$HOME" && sha256sum "$name.tgz" > "$name.sha256" &&
        sha256sum -c "$name.sha256" &&
        transfer "$name") || return 67
    echo "verified-upload $name"
}
clean_pins() {
    test "$(git rev-parse HEAD)" = "$MAIN_REV" || return 65
    git diff --quiet HEAD -- || return 65
    test "$(git -C "$root" rev-parse HEAD)" = "$pin" || return 65
    test -z "$(git -C "$root" status --porcelain)"
}
elapsed() { echo "$SECONDS"; }
record_nostart() {
    "$py" -B "$driver" nostart "$worker" "$label"
}
commit_gate() {
    # Called identically by the worker and the no-fit boundary controls.
    hpack "gate-$label" "$worker/decisions/$label.json" "$log.gate" || return $?
    case $action in
        hold|blocked) return 0 ;;
        start) ;;
        *) return 65 ;;
    esac
    phase=admitted
    clean_pins || return 65
    if (( $(elapsed) + 3500 > limit )); then
        record_nostart || return 66
        hpack "nostart-$label" "$worker/nostart/$label.json" || return $?
        return 75
    fi
    return 0
}
gate_control() (
    # Isolated shell, private throwaway archives, no cloud request and no
    # work command. The Python controls separately validate the real marker.
    set -euo pipefail
    local remaining=$1 expected=$2 rc=0
    HOME=$(mktemp -d)
    trap 'rm -f -- "$HOME"/gate-cell.{tgz,sha256} "$HOME"/nostart-cell.{tgz,sha256} "$HOME"/sent "$HOME"/sample/decisions/cell.json "$HOME"/sample/nostart/cell.json "$HOME"/sample/test.gate; rmdir "$HOME"/sample/{decisions,nostart} "$HOME"/sample "$HOME"' EXIT
    worker="$HOME/sample"
    label=cell
    log="$worker/test"
    action=start
    limit=4000
    mkdir -p "$worker/decisions" "$worker/nostart"
    printf 'synthetic\n' > "$worker/decisions/cell.json"
    : > "$log.gate"
    transfer() {
        printf '%s\n' "$1" >> "$HOME/sent"
        [[ $expected != 67 ]]
    }
    elapsed() { echo "$((limit - remaining))"; }
    record_nostart() { printf 'synthetic\n' > "$worker/nostart/cell.json"; }
    commit_gate > /dev/null 2>&1 || rc=$?
    test "$rc" = "$expected"
    if ((expected == 75)); then
        test -s "$worker/nostart/cell.json"
        test "$(cat "$HOME/sent")" = $'gate-cell\nnostart-cell'
    else
        test ! -e "$worker/nostart/cell.json"
        test "$(cat "$HOME/sent")" = "gate-cell"
    fi
    echo "post-transfer remaining=$remaining exit=$rc"
)
stop_child() {
    if [[ -n $pid ]]; then
        kill -TERM "$pid" 2>/dev/null || true
        for _ in {1..10}; do kill -0 "$pid" 2>/dev/null || break; sleep 1; done
        kill -KILL "$pid" 2>/dev/null || true
        wait "$pid" || true
        pid=
    fi
}
finish() {
    local rc=$?
    trap - EXIT INT TERM
    set +e
    stop_child
    printf 'job=%s\nmode=%s\nphase=%s\nlabel=%s\nexit=%s\nseconds=%s\n' \
        "$job" "$mode" "$phase" "$label" "$rc" "$SECONDS" > "$worker/exit.txt"
    # Recover evidence even if the usual per-cell upload failed. Never replace
    # a remote packet. The coordinator compares any overlapping copies.
    local files=("$worker/exit.txt")
    if ((rc != 0)); then
        files+=("$worker/logs")
        if [[ $label != none ]]; then
            for f in "$worker/decisions/$label.json" "$worker/nostart/$label.json" \
                    "runs/H-post/$label.jsonl" "runs/H-post/$label.jsonl.status"; do
                if test -f "$f"; then files+=("$f"); fi
            done
        fi
    fi
    hpack main-exit "${files[@]}" || rc=67
    exit "$rc"
}
trap finish EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
clean_pins
phase=check
gate_control 3499 75 > "$worker/boundaries.txt"
gate_control 3500 0 >> "$worker/boundaries.txt"
gate_control 3500 67 >> "$worker/boundaries.txt"
test "$(wc -l < "$worker/boundaries.txt")" = 3
timeout -k 5 90 "$py" -B "$driver" check "$worker" > "$worker/check.jsonl" \
    2> "$worker/logs/check.stderr"
test ! -s "$worker/logs/check.stderr"
test "$(wc -l < "$worker/check.jsonl")" = 546
hpack main-check "$worker/check.jsonl" "$worker/logs/check.stderr" "$worker/boundaries.txt"
if [[ $mode == check ]]; then phase=done; exit 0; fi

phase=inventory
rc=0
timeout -k 5 180 "$py" -B "$driver" inventory "$worker" > "$worker/inventory.jsonl" \
    2> "$worker/logs/inventory.stderr" || rc=$?
hpack main-inventory "$worker/inventory.jsonl" "$worker/logs/inventory.stderr"
((rc == 0)) || exit "$rc"
test ! -s "$worker/logs/inventory.stderr"
test "$(wc -l < "$worker/inventory.jsonl")" = 550
if [[ $mode == inventory ]]; then phase=done; exit 0; fi

if [[ $mode == price ]]; then
    phase=price
    timeout -k 5 180 "$py" -B "$driver" price "$worker" "$6" "$7" \
        > "$worker/price.jsonl" 2> "$worker/logs/price.stderr"
    test ! -s "$worker/logs/price.stderr"
    hpack main-price "$worker/price.jsonl" "$worker/logs/price.stderr"
    phase=done
    exit 0
fi
phase=order
timeout -k 5 180 "$py" -B "$driver" order "$worker" "$6" "$7" "$8" "$9" \
    > "$worker/order" 2> "$worker/logs/order.stderr"
test ! -s "$worker/logs/order.stderr"
test -s "$worker/order"
hpack main-order "$worker/order" "$worker/reviewed.json" "$worker/logs/order.stderr"
mapfile -t ordered < "$worker/order"
for label in "${ordered[@]}"; do
    phase=preflight
    clean_pins
    ((SECONDS + 3500 <= limit)) || exit 75
    file="runs/H-post/$label.jsonl"
    test ! -e "$file"
    test ! -e "$file.status"
    log="$worker/logs/$label"
    action=$(timeout -k 3 60 "$py" -B "$driver" decide "$worker" "$label" 2> "$log.gate")
    test ! -s "$log.gate"
    commit_gate
    if [[ $action != start ]]; then continue; fi
    phase=work
    "$py" -B -u "$driver" work "$worker" "$label" </dev/null > "$log.out" 2> "$log.stderr" &
    pid=$!
    started=$SECONDS
    saved=$started
    rc=0
    while kill -0 "$pid" 2>/dev/null; do
        if ((SECONDS - started >= 3340)); then rc=124; stop_child; break; fi
        if ((SECONDS - saved >= 1650)) && test -s "$file"; then
            snapshot="$worker/inflight/$label-$SECONDS.jsonl"
            cp -n "$file" "$snapshot"
            hpack "inflight-$label-$SECONDS" "$snapshot"
            saved=$SECONDS
        fi
        sleep 1
    done
    if [[ -n $pid ]]; then wait "$pid" || rc=$?; pid=; fi
    phase=receipt
    (set -C; printf '%s\n' "$rc" > "$file.status")
    parts=("$file.status" "$log.stderr")
    if test -f "$log.started"; then parts+=("$log.started"); fi
    if test -s "$file"; then parts+=("$file"); fi
    hpack "cell-$label" "${parts[@]}"
    ((rc == 0)) || exit "$rc"
    test ! -s "$log.stderr"
    clean_pins
    phase=verification
    timeout -k 3 60 "$py" -B "$driver" verify "$worker" "$label" \
        > "$log.verified" 2> "$log.verify-error"
    test ! -s "$log.verify-error"
    hpack "verified-$label" "$log.verified" "$log.verify-error"
done
phase=done
)
