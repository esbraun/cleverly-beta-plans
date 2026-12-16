#!/bin/bash
# X143 part 2 acceptance gate, rule of plan rev 7 section 4 (the X181 owner's rule): the audit's
# commit 4e57880a and the branch head, both pinned detached checkouts, same session, interleaved,
# five repeats each, default threads, nothing else running. Judged on medians.
H=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
S=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad
PY=/home/user/cleverly-tmle/.venv/bin/python
cd $H
nproc
for w in p2gate p2audit; do
  echo "$w $(git -C $S/$w rev-parse HEAD) dirty=$(git -C $S/$w status --porcelain | wc -l)"
  sha256sum $S/$w/src/cleverly/sensitivity/{balance_time,_balance_time_bands,_balance_bands}.py
done
sha256sum $S/p2proto/p03_scale.py
for rep in 1 2 3 4 5; do
for arm in audit new; do
  src=$S/p2gate/src; [ $arm = audit ] && src=$S/p2audit/src
  for block in long_balance_split long; do
    echo "== rep $rep $arm $block load $(cut -d' ' -f1-3 /proc/loadavg) $(date -u +%H:%M:%S)"
    PYTHONPATH=$src:$H timeout 3000 $PY $S/p2proto/p03_scale.py $block 100000 100 2>&1 | grep '^{'
  done
done
done
for w in p2gate p2audit; do
  echo "$w after $(git -C $S/$w rev-parse HEAD) dirty=$(git -C $S/$w status --porcelain | wc -l)"
done
echo DONE
