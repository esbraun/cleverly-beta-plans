#!/usr/bin/env bash
PY=/home/user/cleverly-tmle/.venv/bin/python
src() { [ $1 = head ] && echo /tmp/wt-x142g/src || echo /tmp/wt-base/src; }
for c in "20000 50" "40000 100" "100000 100" "300000 100"; do for s in base head; do
  echo "{\"side\":\"$s\",\"mode\":\"mem\",\"r\":$(PYTHONPATH=$(src $s) OMP_NUM_THREADS=1 $PY cov.py $c 19 mem)}"; done; done
for r in 1 2 3 4 5; do
  if [ $((r % 2)) = 1 ]; then order="base head"; else order="head base"; fi
  for s in $order; do for d in 41 1; do
    echo "{\"side\":\"$s\",\"mode\":\"draw\",\"run\":$r,\"r\":$(PYTHONPATH=$(src $s) OMP_NUM_THREADS=1 $PY cov.py 100000 100 $d time)}"; done; done
  for s in $order; do
    echo "{\"side\":\"$s\",\"mode\":\"small\",\"run\":$r,\"r\":$(PYTHONPATH=$(src $s) OMP_NUM_THREADS=1 $PY cov.py 10000 20 199 time)}"; done
done
echo DONE
