#!/bin/bash
# Pilots of X106 part E (plan section 4): 5 alternating pairs per cell at its first n.
set -u
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
B=/home/user/wt-base; C=/home/user/wt-cand
for spec in "A 10000" "A 100000" "P 100000" "D 100000" "W 100000"; do
  set -- $spec
  python3 compare.py run --cell $1 --n $2 --pairs 5 --label pilot --out /tmp/claude-0/-home-user/2d48e66f-95e4-5816-95e0-150dcb4ac7c7/scratchpad/e/results/pilot.jsonl --baseline $B --candidate $C --python $PY
done
$PY compare.py summary --out /tmp/claude-0/-home-user/2d48e66f-95e4-5816-95e0-150dcb4ac7c7/scratchpad/e/results/pilot.jsonl > /tmp/claude-0/-home-user/2d48e66f-95e4-5816-95e0-150dcb4ac7c7/scratchpad/e/results/pilot-summary.jsonl
echo PILOTS-DONE
