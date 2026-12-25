#!/bin/sh
# The 25 whole-fit memory cells of SELECTION (X169-F2), again on the X140 code, by the probes of
# tests/diagnostics/x169_f2_memory unchanged. usage: run.sh CLEVERLY_CHECKOUT OUT_DIR [JOBS]
cd "$(dirname "$0")/../../.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="external-review/library-audit-2026-12-06:$1/src" PY="$1/.venv/bin/python" PROBE="$1/tests/diagnostics/x169_f2_memory" OUT="$2"
mkdir -p "$OUT"
# p06 differs from p08 in its printed columns alone; p08 runs its four cells here.
xargs -P "${3:-3}" -L 1 sh -c 'f="$OUT/$(echo "$*" | tr " ,=" "___").out"; [ -s "$f" ] || { "$PY" "$PROBE/$0.py" "$@" > "$f.part" 2>&1; mv "$f.part" "$f"; }' <<CELLS
p08 30000 5 20 10
p08 8000 20 20 10
p08 4000 20 40 20
p08 2000 5 20 all
p07 2000 20 10,20 2
p07 2000 5 1,2,3,4,5,6,7,8,9,10 2
p07 2000 20 10 2 1 pooled
p07 2000 20 10 2
p08 4000 5 10 all
p08 8000 5 20 10,20
p07 2000 20 10 1
p08 4000 5 40 20
p08 8000 5 20 10
p08 4000 5 20 10 selection_folds=10
p07 4000 5 10 2
p07 4000 5 10 2 1 pooled
p08 4000 20 5 3
p07 2000 5 10 2 1 pooled
p07 2000 5 10 2 2
p08 4000 5 5 all
p08 4000 5 20 10
p08 4000 5 20 10 penalty=False
p07 2000 5 20 2
p07 2000 5 1 2
p08 4000 5 5 3
CELLS
