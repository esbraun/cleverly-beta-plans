#!/bin/sh
# The acceptance runs of comparison plan rev 2.1, section 6, in order.
set -u
PY=/home/user/cleverly-tmle/.venv/bin/python
B=/tmp/claude-0/wt/base; C=/tmp/claude-0/wt/cand
$PY drive.py candidate $C 1000000 untraced 1 120
for n in 2000 4000 8000; do
  t=300; [ $n = 4000 ] && t=900; [ $n = 8000 ] && t=1800
  $PY drive.py candidate $C $n traced 1 $t
  $PY drive.py candidate $C $n untraced 1 $t
  $PY drive.py baseline $B $n untraced 1 $t
done
# 1k pilot: 5 alternating pairs, baseline first.
for i in 1 2 3 4 5; do
  $PY drive.py baseline $B 1000 untraced 1 300
  $PY drive.py candidate $C 1000 untraced 1 300
done
echo DONE
