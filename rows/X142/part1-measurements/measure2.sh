#!/bin/bash
PY=/home/user/cleverly-tmle/.venv/bin/python
A=/home/user/cleverly-tmle/src; B=/tmp/wt-x142/src
D=/tmp/claude-0/x142; OUT=$D/runs/cells2.jsonl
run() { local side=$1 cell=$2; shift 2; local src=$A; [ $side = B ] && src=$B
  local line; line=$(cd $D/probes && PYTHONPATH=$src $PY "$@" 2>/dev/null | tail -1)
  echo "{\"side\": \"$side\", \"cell\": \"$cell\", \"result\": ${line:-null}}" >> $OUT; }
for s in A B B A; do run $s H-S-100k p05_memory.py 100000 100 history; done
echo DONE >> $OUT
