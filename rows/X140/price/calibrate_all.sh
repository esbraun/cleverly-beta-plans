#!/bin/sh
# The cells of X169-F1, one after another on a quiet machine. usage: calibrate_all.sh CLEVERLY_CHECKOUT
cd "$(dirname "$0")/../../.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="external-review/library-audit-2026-12-06:$1/src"
D=rows/X140/price/calibration
while read -r n p t r; do
  "$1/.venv/bin/python" rows/X140/price/calibrate.py "$n" "$p" "$t" "$r" "$D/n${n}_p${p}_T${t}.jsonl"
done <<CELLS
2000 5 20 3
2000 20 20 3
2000 50 20 3
2000 100 20 3
8000 5 20 3
8000 20 10 3
8000 20 20 3
8000 20 40 3
8000 50 20 3
32000 5 20 3
32000 20 20 2
32000 50 20 2
CELLS
"$1/.venv/bin/python" rows/X140/price/calibrate.py 100000 100 20 1 "$D/r0_n100000_p100_T20.jsonl"
