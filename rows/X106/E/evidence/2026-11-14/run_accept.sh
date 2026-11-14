#!/bin/bash
# Acceptance runs of X106 part E in the part thread (plan section 4); counts from the pilots.
set -u
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
B=/home/user/wt-base; C=/home/user/wt-cand
R=/tmp/claude-0/-home-user/2d48e66f-95e4-5816-95e0-150dcb4ac7c7/scratchpad/e/results
for spec in "A 10000 7" "A 100000 7" "P 100000 7" "D 100000 7" "W 100000 7"; do
  set -- $spec
  python3 compare.py run --cell $1 --n $2 --pairs $3 --label accept --out $R/accept.jsonl --baseline $B --candidate $C --python $PY
done
$PY compare.py summary --gain 2.0 --out $R/accept.jsonl > $R/accept-summary.jsonl
echo ACCEPT-DONE
