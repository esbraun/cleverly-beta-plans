#!/bin/bash
# Sourced by short.sh on a fresh, assigned worker. Preserve every started part.
set -euo pipefail
[[ $job =~ ^b2-wide-[a-z0-9-]+$ && $# == 5 ]] || exit 64
deadline=$3
rung=$4
assign=$5
[[ $deadline =~ ^[1-9][0-9]+$ ]] && (( deadline >= 4200 && deadline <= 13900 )) || exit 64
if [[ $rung == auto ]]; then
    [[ $assign == refute ]] || exit 64
else
    [[ $rung =~ ^(30000|100000|300000|1000000)$ ]] || exit 64
    [[ $assign =~ ^(ate|ep|rule|gain|rank)(,(ate|ep|rule|gain|rank))*$ ]] || exit 64
fi
out=runs/B2-wide
log="$out/release/$job"
mkdir -p "$out/release"
mkdir "$log"
gate=probes/B2/wide_gate.py
record_gate() {
    local label=$1
    shift
    local rc=0
    "$py" -B "$gate" "$@" >"$log/$label.json" 2>"$log/$label.stderr" || rc=$?
    sed -i "s|$HOME|<worker>|g" "$log/$label.stderr"
    printf '%s\n' "$rc" > "$log/$label.status"
    save_part "$job-$label" "$log/$label".{json,stderr,status}
    cat "$log/$label.json"
    if (( rc != 0 )); then echo "invalid records: $label"; exit 66; fi
}
record_gate controls controls
# Keep the original governor and cell byte-identical. The ATE wrapper only adds plans.
preview="$HOME/b2-preview"
mkdir "$preview"
cp probes/B2/wide.py "$preview/wide.py"
cp probes/B2/wide_cell.py "$preview/pilot_cell.py"
cp probes/B2/wide_preview.py "$preview/wide_cell.py"
for stage in ate ep rule gain rank refute; do
    if [[ ,$assign, != *",$stage,"* ]]; then continue; fi
    if (( SECONDS+3900 >= deadline )); then echo "reservation boundary $stage"; exit 75; fi
    record_gate "$stage-pre" pre "$rung" "$stage"
    n=$("$py" -B -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["n"] if d["launch"] else "hold")' "$log/$stage-pre.json")
    if [[ $n == hold ]]; then echo "capacity hold $stage"; continue; fi
    [[ $n =~ ^(30000|100000|300000|1000000)$ ]] || exit 64
    prefix="$out/$n-$stage"
    part="b2-$n-$stage"
    test -z "$(find "$out" -maxdepth 1 -name "$n-$stage.*" -print -quit)" || exit 75
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    test -z "$(git -C "$root" status --porcelain)"
    driver=probes/B2/wide.py
    if [[ $stage == ate ]]; then driver="$preview/wide.py"; fi
    if (( SECONDS+3750 >= deadline )); then echo "reservation boundary $stage"; exit 75; fi
    one "$part" "$prefix" 3570 "$driver" "$n" "$stage" &
    worker=$!
    begin=$SECONDS
    snapshot=0
    failed=0
    while kill -0 "$worker" 2>/dev/null; do
        if (( SECONDS-begin >= 600 )) && [[ -s $prefix.jsonl && ! -e $prefix.status ]]; then
            snapshot=$((snapshot+1))
            snap="$log/$stage-inflight-$snapshot.jsonl"
            # A nonterminal prefix is evidence only, never a completed fit or a restart point.
            sed "s|$HOME|<worker>|g" "$prefix.jsonl" > "$snap"
            save_part "$job-$stage-inflight-$snapshot" "$snap" &
            uploader=$!
            wait "$uploader" || failed=1
            begin=$SECONDS
        fi
        sleep 2
    done
    wait "$worker" || exit 74
    test -z "$(git -C "$root" status --porcelain)"
    if (( failed != 0 )); then echo "partial upload failed"; exit 74; fi
    rc=$(cat "$prefix.status")
    if [[ $rc != 0 ]]; then echo "inspect stopped cell $part $rc"; exit "$rc"; fi
    record_gate "$stage-post" post "$n" "$stage"
done
