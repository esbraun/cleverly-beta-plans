#!/bin/bash
# X142 part 1 cell H-L: the LTMLE history call at R0 (X179's spec), baseline then candidate.
PY=/home/user/cleverly-tmle/.venv/bin/python
H=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
cd $H
for side in A B; do
  src=/home/user/cleverly-tmle/src; [ $side = B ] && src=/tmp/wt-x142/src
  PYTHONPATH=$src:$H $PY -m harness cell ../../rows/X179/scale/specs/R0-ltmle-history.json --out /tmp/claude-0/x142/runs/H-L-$side > /tmp/claude-0/x142/runs/H-L-$side.log 2>&1
  echo "$side done $?" >> /tmp/claude-0/x142/runs/H-L.status
done
