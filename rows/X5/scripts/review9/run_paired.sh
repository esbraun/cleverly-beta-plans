#!/bin/bash
# Review 9 paired fits; OUT is a scratch folder (jsonl not committed).
OUT=$1
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=/home/user/x5r9:../plan:../route
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY paired_fit.py $OUT/S8000.jsonl 8000 600 0 4 x5r9-paired-n8000
$PY paired_fit.py $OUT/S2000.jsonl 2000 1500 0 4 x5r9-paired-n2000
echo done
