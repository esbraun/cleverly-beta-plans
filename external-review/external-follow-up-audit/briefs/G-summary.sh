#!/bin/bash
# Read fixed records only, in a clean checkout after both assignments close.
set -euo pipefail
out=runs/G-main
test "$(find "$out" -name '*.json.gz' | wc -l)" -eq 4100
test -z "$(find "$out" -name '*.part' -o -name '*.pending')"
for group in primary descriptive; do
    cells=continuous,binary,panel,dummy_outcome,simulated_outcome,plasmode,reassignment,survival
    hi=500
    if [[ $group == descriptive ]]; then cells=descriptive; hi=100; fi
    one "summary-$group" "$out/summary-$group" 360 probes/G/main.py "$cells" 0 "$hi" --summarize
    test "$(cat "$out/summary-$group.status")" = 0
done
one summary-accounting "$out/summary-accounting" 120 probes/G/report.py
test "$(cat "$out/summary-accounting.status")" = 0
