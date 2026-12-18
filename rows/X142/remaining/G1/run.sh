#!/usr/bin/env bash
# X142 G1 kernel cells: base = G2 head (/tmp/wt-x142g), head = G1 (/tmp/wt-x142g1).
PY=/home/user/cleverly-tmle/.venv/bin/python
src() { [ $1 = head ] && echo /tmp/wt-x142g1/src || echo /tmp/wt-x142g/src; }
for c in "20000 50" "40000 100" "100000 100" "300000 100"; do for s in base head; do
  echo "{\"side\":\"$s\",\"mode\":\"mem\",\"r\":$(PYTHONPATH=$(src $s) OMP_NUM_THREADS=1 $PY cov.py $c 19 mem)}"; done; done
for r in 1 2 3; do
  if [ $((r % 2)) = 1 ]; then order="base head"; else order="head base"; fi
  for s in $order; do
    echo "{\"side\":\"$s\",\"mode\":\"time\",\"run\":$r,\"r\":$(PYTHONPATH=$(src $s) OMP_NUM_THREADS=1 $PY cov.py 100000 100 1 time)}"
    echo "{\"side\":\"$s\",\"mode\":\"small\",\"run\":$r,\"r\":$(PYTHONPATH=$(src $s) OMP_NUM_THREADS=1 $PY cov.py 10000 20 199 time)}"; done
done
echo DONE
