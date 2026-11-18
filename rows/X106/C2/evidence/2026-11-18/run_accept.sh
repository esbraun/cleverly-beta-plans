#!/bin/sh
# C2 plan section 6: acceptance pairs at 1k, 4k and 8k, sized by plan 2.2's formula from the
# 5-pair pilot (size_c2.py: 7 pairs at every size and metric), baseline first in each pair.
set -u
PY=/home/user/cleverly-tmle/.venv/bin/python
B=/tmp/claude-0/wt/base; C=/tmp/claude-0/wt/cand
for n in 1000 4000 8000; do
  t=600; [ $n = 8000 ] && t=3600
  for i in 1 2 3 4 5 6 7; do
    $PY drive.py baseline $B $n plain 1 $t accept
    $PY drive.py candidate $C $n plain 1 $t accept
  done
done
echo DONE
