#!/bin/bash
# Source only from wave.sh. One independent read-only notebook per installation.
set -euo pipefail
out=runs/A-3
mkdir "$out"
declare -A ids=()
for kind in source wheel; do
    prior=runs/A-1/$kind/65.json
    test -f "$prior"
    "$py" -B - "$prior" <<'PY'
import json, sys
r=json.load(open(sys.argv[1]))
assert r["status"]==124 and r["stderr"].strip()=="CELL TIMEOUT"
assert r["events"][-1]=={"start":"docs/examples/twins-causal-inference.ipynb"}
PY
done
for kind in source wheel; do
    exe=$py
    if [[ $kind == wheel ]]; then exe=$wheel; fi
    echo "starting $kind"
    setsid timeout --foreground -k 10 9400 "$exe" -u -B probes/A/pages.py "$root" 65/68 twins-causal-inference > "$out/$kind.jsonl" 2> "$out/$kind.stderr" &
    ids[$kind]=$!
done
tick=$SECONDS
while (( ${#ids[@]} )); do
    if ! awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo; then
        for pid in "${ids[@]}"; do kill -TERM -- "-$pid" || true; done
    fi
    for kind in "${!ids[@]}"; do
        pid=${ids[$kind]}
        if ! kill -0 "$pid" 2>/dev/null; then
            rc=0
            wait "$pid" || rc=$?
            sed -i "s|$HOME|<worker>|g" "$out/$kind.stderr"
            echo "$rc" > "$out/$kind.status"
            save_part "twins-$kind" "$out/$kind".{jsonl,status,stderr}
            unset 'ids[$kind]'
        fi
    done
    if (( SECONDS-tick >= 120 )); then
        tick=$SECONDS
        for kind in "${!ids[@]}"; do
            file="$out/$kind-$tick.txt"
            sed '$d' "$out/$kind.jsonl" > "$file"
            if [[ -s $file ]]; then save_part "twins-$kind-$tick" "$file"; fi
        done
    fi
    sleep 2
done
