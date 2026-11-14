#!/bin/bash
# usage: pair.sh <config> <n> <tag> <first-arm: base|cand>
set -u
cfg=$1; n=$2; tag=$3; first=$4
second=$([ "$first" = base ] && echo cand || echo base)
for arm in $first $second; do
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/user/x106b-$arm/src timeout $TMO /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/x106b-evidence/run_one.py /home/user/x106b-$arm $cfg $n \
    /home/user/x106b-evidence/raw/$arm.jsonl /home/user/x106b-evidence/raw/${tag}_${arm}.csv \
    > /home/user/x106b-evidence/raw/${tag}_${arm}.log 2>&1
  echo "$tag $arm exit=$?" >> /home/user/x106b-evidence/raw/exits.txt
done
