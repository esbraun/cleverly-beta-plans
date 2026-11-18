#!/bin/sh
# C2 plan section 6: 5-pair pilots at 1k, 4k and 8k (baseline first), then one 8k zero-resident.
set -u
PY=/home/user/cleverly-tmle/.venv/bin/python
B=/tmp/claude-0/wt/base; C=/tmp/claude-0/wt/cand
for n in 1000 4000 8000; do
  t=600; [ $n = 8000 ] && t=3600
  for i in 1 2 3 4 5; do
    $PY drive.py baseline $B $n plain 1 $t pilot
    $PY drive.py candidate $C $n plain 1 $t pilot
  done
done
$PY drive.py candidate $C 8000 zero-resident 1 7200 zero-resident
echo DONE
