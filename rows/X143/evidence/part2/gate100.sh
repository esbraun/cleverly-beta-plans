#!/bin/bash
# X143 part 2 acceptance gate (plan rev 6, section 4): the audit's commit 4e57880a and the branch
# head, same session, interleaved, two repeats, default threads, nothing else running.
H=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
S=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad
PY=/home/user/cleverly-tmle/.venv/bin/python
cd $H
nproc; git -C $S/p2 log --oneline -1; git -C $S/p2audit log --oneline -1
for rep in 1 2; do
for arm in audit new; do
  src=$S/p2/src; [ $arm = audit ] && src=$S/p2audit/src
  for block in long_balance_split long; do
    echo "== rep $rep $arm $block load $(cut -d' ' -f1-3 /proc/loadavg)"
    PYTHONPATH=$src:$H timeout 3000 $PY $S/p2proto/p03_scale.py $block 100000 100 2>&1 | grep '^{'
  done
done
done
for arm in audit new; do
  src=$S/p2/src; [ $arm = audit ] && src=$S/p2audit/src
  echo "== $arm point balance_split load $(cut -d' ' -f1-3 /proc/loadavg)"
  PYTHONPATH=$src:$H timeout 3000 $PY $S/p2proto/p03_scale.py balance_split 100000 100 2>&1 | grep '^{'
done
echo DONE
