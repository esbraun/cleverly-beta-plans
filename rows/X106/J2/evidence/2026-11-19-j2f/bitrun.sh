#!/bin/bash
# Usage: bitrun.sh ARM_NAME ARM_ROOT OUT.jsonl config...   (one fresh process per configuration)
name=$1; root=$2; out=$(realpath -m "$3"); shift 3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd)
cd /tmp
for c in "$@"; do
  PYTHONPATH=$root/src /home/user/cleverly-tmle/.venv/bin/python "$HERE/bitcells.py" "$root" "$out" "$c"
done
