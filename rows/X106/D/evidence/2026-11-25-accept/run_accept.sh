#!/bin/bash
# Acceptance pairs (n from size.py pilot, plan 2.2) then the candidate-only completion cells.
set -u
E=$(dirname "$(readlink -f "$0")")
export BASE=/home/user/x106-d-base CAND=/home/user/x106-d-impl
PY=/home/user/x106-d/.venv/bin/python
run() { $PY "$E/pairs.py" "$@"; }
run S1 7 "$E/accept-S1.jsonl" > "$E/accept-S1.log" 2>&1
run M1 7 "$E/accept-M1.jsonl" > "$E/accept-M1.log" 2>&1
run M2T2 8 "$E/accept-M2T2.jsonl" > "$E/accept-M2T2.log" 2>&1
run M3 7 "$E/accept-M3.jsonl" > "$E/accept-M3.log" 2>&1
run M5 7 "$E/accept-M5.jsonl" > "$E/accept-M5.log" 2>&1
for i in 0 1 2 3 4 5 6; do
  if [ $((i % 2)) -eq 0 ]; then a=""; b="--force-dense"; else a="--force-dense"; b=""; fi
  run M4 1 "$E/accept-M4.jsonl" --candidate-only $a >> "$E/accept-M4.log" 2>&1
  run M4 1 "$E/accept-M4.jsonl" --candidate-only $b >> "$E/accept-M4.log" 2>&1
done
# Completion cells, candidate only, once each.  C1 under a 14 GiB address-space cap.
run C1 1 "$E/complete.jsonl" --candidate-only --mem-cap-gib 14 >> "$E/complete.log" 2>&1
run C1s 1 "$E/complete.jsonl" --candidate-only >> "$E/complete.log" 2>&1
run C3 1 "$E/complete.jsonl" --candidate-only >> "$E/complete.log" 2>&1
run C2 1 "$E/complete.jsonl" --candidate-only >> "$E/complete.log" 2>&1
if tail -1 "$E/complete.jsonl" | grep -q '"status": "DataError'; then
  run C2 1 "$E/complete.jsonl" --candidate-only --max-memory-gib 6 >> "$E/complete.log" 2>&1
fi
echo accept done
