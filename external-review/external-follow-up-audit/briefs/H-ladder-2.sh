#!/bin/bash
# Source from short.sh. New worker per assignment, no concurrent timing jobs.
set -euo pipefail
out=runs/H-ladder-2
mkdir -p "$out"
case "$job" in
    scale2-early) batches=(light learn) ;;
    scale2-light-wide) batches=(light-wide) ;;
    scale2-learn-mid) batches=(learn-mid) ;;
    scale2-learn-edge) batches=(learn-edge) ;;
    scale2-learn-joint) batches=(learn-joint) ;;
    *) exit 64 ;;
esac
[[ $limit_s =~ ^[0-9]+$ ]] && (( limit_s >= 3600 && limit_s <= 43200 )) || exit 65
if [[ $job == scale2-early && ! -f "$out/controls.jsonl" ]]; then
    one controls "$out/controls" 600 probes/H1/axis_controls.py
    test "$(cat "$out/controls.status")" = 0
    test -z "$(git -C "$root" status --porcelain)"
    echo "awaiting controls"
    for _ in {1..180}; do
        if test -e "$HOME/checked"; then break; fi
        sleep 5
    done
    test -e "$HOME/checked" || exit 75
fi
for batch in "${batches[@]}"; do
    listing="$HOME/$batch.cells"
    "$py" -B probes/H1/axis.py list "$batch" > "$listing"
    test -s "$listing"
    while read -r family level n p; do
        file="$out/$family-$level-$n-$p.jsonl"
        if [[ -e $file || -e $file.status ]]; then
            git ls-files --error-unmatch -- "$file" "$file.status" > /dev/null
            "$py" -B - "$file" <<'PY'
import json,sys
p=sys.argv[1]
rows=list(map(json.loads,open(p)))
assert open(p+'.status').read().strip()=='0'
assert rows[-1]['status']=='completed' and rows[-1]['counts_match']
PY
            continue
        fi
        if (( SECONDS+3500 > limit_s )); then echo "reservation boundary $batch"; exit 75; fi
        test "$(git -C "$root" rev-parse HEAD)" = "$pin"
        awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo
        part="$family-${level,,}-$n-$p"
        echo "starting $part"
        rc=0
        "$py" -B -u probes/H1/axis.py run "$family" "$level" "$n" "$p" </dev/null || rc=$?
        printf '%s\n' "$rc" > "$file.status"
        if [[ ! -s $file ]]; then
            save_part "$part" "$file.status"
            exit 66
        fi
        save_part "$part" "$file" "$file.status"
        test -z "$(git -C "$root" status --porcelain)"
        case "$rc" in
            0|75) ;;
            *) exit "$rc" ;;
        esac
    done < "$listing"
done
