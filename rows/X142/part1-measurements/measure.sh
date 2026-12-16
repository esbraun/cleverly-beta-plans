#!/bin/bash
# X142 part 1 acceptance cells: baseline (main e211f7cd) A, candidate B, alternating.
PY=/home/user/cleverly-tmle/.venv/bin/python
A=/home/user/cleverly-tmle/src; B=/tmp/wt-x142/src
D=/tmp/claude-0/x142; OUT=$D/runs/cells.jsonl
run() { # side cell args...
  local side=$1 cell=$2; shift 2; local src=$A; [ $side = B ] && src=$B
  local line; line=$(cd $D/probes && PYTHONPATH=$src $PY "$@" 2>/dev/null | tail -1)
  echo "{\"side\": \"$side\", \"cell\": \"$cell\", \"result\": ${line:-null}}" >> $OUT
}
# noise pilot: H-S at 10k, five pairs
for i in 1 2 3 4 5; do run A H-S-10k p05_memory.py 10000 100 history; run B H-S-10k p05_memory.py 10000 100 history; done
for c in "H-P-100k p05_memory.py 100000 100 plan" ; do set -- $c; for s in A B B A; do run $s "$@"; done; done
for c in "H-S-100k p05_memory.py 100000 100 history" "H-W-100k p05_memory.py 100000 300 history" "C-D-100k coverage_probe.py 100000 100" "H-S-300k p05_memory.py 300000 100 history"; do
  set -- $c; run A "$@"; run B "$@"
done
run B H-S-1M p05_memory.py 1000000 100 history
echo DONE >> $OUT
