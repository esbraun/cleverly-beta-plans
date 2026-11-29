#!/bin/bash
# The route check runs (route.md). OUT is a scratch folder; the jsonl files are not committed.
OUT=$1
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH=/home/user/x5cons:../plan
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY route_fit.py $OUT/S8000.jsonl S 8000 1000 0 4 x5s-route-n8000
for L in S_cont S Sv S0; do
  $PY route_fit.py $OUT/cc2_$L.jsonl $L 2000 1000 1000 4 x5s-calib-correct-hr
done
echo done
