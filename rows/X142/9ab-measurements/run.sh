#!/bin/bash
# 9ab measurements (plan-9ab section 5). A = branch claude/x142-9y (9y not yet merged), B = 9y + claude/x142-9ab.
set -u
PY=/home/user/cleverly-tmle/.venv/bin/python
A=${A:-/tmp/wt-x142c/src}; B=${B:-/tmp/wt-x142f/src}
HERE=$(pwd); H=$(cd ../../../external-review/library-audit-2026-12-06 && pwd); P5=$H/evidence/X143/evidence/part5
OUT=${OUT:-/tmp/x142-9ab-out}; mkdir -p $OUT
run() { (cd $P5 && PYTHONPATH=$1:$H:$P5 $PY $HERE/diag_fitmem_abs.py $2 $3 2>&1 | grep FITMEM | sed "s|^|$4 |"); }
for i in 1 2 3; do run $A 30000 vec A; run $B 30000 vec B; done > v30.out
for i in 1 2 3; do run $A 100000 vec A; run $B 100000 vec B; done > v100.out
(run $A 30000 mtp A; run $B 30000 mtp B) > m30.out
(run $A 30000 vecd A; run $B 30000 vecd B) > vd30.out
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
(cd $H && PYTHONPATH=$A:$H:$P5 $PY $HERE/q_eq.py $OUT/qA.npz > $OUT/qA.log 2>&1)
(cd $H && PYTHONPATH=$B:$H:$P5 $PY $HERE/q_eq.py $OUT/qB.npz > $OUT/qB.log 2>&1)
$PY -c "
import numpy as np; a=np.load('$OUT/qA.npz'); b=np.load('$OUT/qB.npz')
same=all(a[k].tobytes()==b[k].tobytes() for k in a.files); print('Q-eq', 'identical' if same else 'DIFFERENT'); print(a['values'])" > q_eq.out
unset OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS
run $B 1000000 vec B > v1m.out
echo ALL DONE > done.flag
