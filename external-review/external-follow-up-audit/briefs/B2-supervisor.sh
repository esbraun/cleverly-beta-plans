#!/bin/bash
# Source in short.sh only after review. Pilot, no production sizes.
set -euo pipefail
[[ $job =~ ^b2-pilot-[a-z0-9-]+$ ]] || exit 64
deadline=$3
assign=$4
[[ $deadline =~ ^[0-9]+$ ]] && ((deadline>=1500 && deadline<=10800)) || exit 64
[[ $assign =~ ^(ate|ep|rule|gain|rank|refute)(,(ate|ep|rule|gain|rank|refute))*$ ]] || exit 64
n=10000
out=runs/B2-wide
mkdir -p "$out"
for stage in ate ep rule gain rank refute; do
    if [[ ,$assign, != *",$stage,"* ]]; then continue; fi
    if (( SECONDS+1350>=deadline )); then echo "reservation boundary $stage"; exit 75; fi
    awk '/MemAvailable/ {exit ($2<8388608)}' /proc/meminfo
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    one "b2-$n-$stage" "$out/$n-$stage" 1200 probes/B2/wide.py "$n" "$stage"
    test -z "$(git -C "$root" status --porcelain)"
    rc=$(cat "$out/$n-$stage.status")
    if [[ $rc != 0 ]]; then echo "HOLD $stage $rc"; exit "$rc"; fi
done
