#!/bin/bash
# X143 part 3 gate, plan-part3.md rev 4 section 5: main 5535a74b (p3base) and the head (p3gate),
# pinned detached checkouts, interleaved, five repeats, default threads, nothing else running.
# Fits pickled once per cell by `p3_gate.py fit` (main checkout); each call is a fresh process.
H=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
S=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad
E=$S/p3g/p3_gate.py
PY=/home/user/cleverly-tmle/.venv/bin/python
cd $H
nproc
for w in p3base p3gate; do
  echo "$w $(git -C $S/$w rev-parse HEAD) dirty=$(git -C $S/$w status --porcelain | wc -l)"
done
sha256sum $E $S/p3g/c300_2.pkl $S/p3g/c300_3.pkl $S/p3g/c100_2.pkl
for rep in 1 2 3 4 5; do
  for cell in c300_2 c300_3 c100_2; do
    for w in p3base p3gate; do
      echo "== rep $rep $w $cell load $(cut -d' ' -f1-3 /proc/loadavg) $(date -u +%H:%M:%S)"
      PYTHONPATH=$S/$w/src:$H timeout 1500 $PY $E call $S/p3g/$cell.pkl 2>&1 | grep '^{' | sed 's/"table_fields": \[[^]]*\], //'
    done
  done
done
for w in p3base p3gate; do
  echo "$w after $(git -C $S/$w rev-parse HEAD) dirty=$(git -C $S/$w status --porcelain | wc -l)"
done
echo DONE
