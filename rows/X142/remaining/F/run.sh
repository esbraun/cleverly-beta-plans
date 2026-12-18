#!/usr/bin/env bash
PY=/home/user/cleverly-tmle/.venv/bin/python
for c in "10000 20" "20000 100" "100000 100" "300000 100"; do
  for side in base head; do src=/tmp/wt-base/src; [ $side = head ] && src=/tmp/wt-x142r/src
    echo "{\"side\":\"$side\",\"mode\":\"mem\",\"r\":$(PYTHONPATH=$src OMP_NUM_THREADS=1 $PY kernel.py $c mem)}"; done
  for r in 1 2 3 4 5; do
    if [ $((r % 2)) = 1 ]; then order="base head"; else order="head base"; fi
    for side in $order; do src=/tmp/wt-base/src; [ $side = head ] && src=/tmp/wt-x142r/src
      echo "{\"side\":\"$side\",\"mode\":\"time\",\"run\":$r,\"r\":$(PYTHONPATH=$src OMP_NUM_THREADS=1 $PY kernel.py $c time)}"; done
  done
done
echo DONE
