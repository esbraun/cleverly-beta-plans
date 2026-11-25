#!/bin/bash
# Pilot: 5 alternating pairs per claim cell (plan 2.2), serial on the 4-core cloud machine.
set -u
E=$(dirname "$(readlink -f "$0")")
export BASE=/home/user/x106-d-base CAND=/home/user/x106-d-impl
PY=/home/user/x106-d/.venv/bin/python
for cell in S1 M2T2 M3 M5 M1 J1; do
  $PY "$E/pairs.py" $cell 5 "$E/pilot-$cell.jsonl" > "$E/pilot-$cell.log" 2>&1
done
# M4: candidate only, sparse against forced dense, alternating.
for i in 0 1 2 3 4; do
  if [ $((i % 2)) -eq 0 ]; then a=""; b="--force-dense"; else a="--force-dense"; b=""; fi
  $PY "$E/pairs.py" M4 1 "$E/pilot-M4.jsonl" --candidate-only $a >> "$E/pilot-M4.log" 2>&1
  $PY "$E/pairs.py" M4 1 "$E/pilot-M4.jsonl" --candidate-only $b >> "$E/pilot-M4.log" 2>&1
done
echo pilots done
