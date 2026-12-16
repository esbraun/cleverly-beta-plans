#!/bin/bash
# Q-eq, D-small, D-30 (one A B B A pair each), then D-R0 (A, A, B). A = main 69c0b783, B = candidate.
set -u
PY=/home/user/cleverly-tmle/.venv/bin/python
A=/tmp/wt-x142base/src; B=/tmp/wt-x142b/src
HERE=$(pwd); H=$(cd ../../../external-review/library-audit-2026-12-06 && pwd)
OUT=${OUT:-/tmp/x142p2-out}; mkdir -p $OUT
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHONPATH=$A $PY q_eq.py $OUT/q_eq_A.npz > $OUT/q_eq_A.log 2>&1
PYTHONPATH=$B $PY q_eq.py $OUT/q_eq_B.npz > $OUT/q_eq_B.log 2>&1
$PY compare_q_eq.py $OUT/q_eq_A.npz $OUT/q_eq_B.npz > q_eq.out 2>&1
unset OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS
cell() { # name spec arm tag
  src=$A; [ $3 = B ] && src=$B
  (cd $H && PYTHONPATH=$src:$H $PY -m harness cell $2 --out $OUT/$1-$4 > $OUT/$1-$4.log 2>&1)
  echo "$1 $4 done $(date -u +%H:%M:%S)" >> cells.progress
}
cell D-small $H/../../rows/X142/X156-scale/specs/pilot-den.json A A1
cell D-small $H/../../rows/X142/X156-scale/specs/pilot-den.json B B1
cell D-small $H/../../rows/X142/X156-scale/specs/pilot-den.json B B2
cell D-small $H/../../rows/X142/X156-scale/specs/pilot-den.json A A2
cell D-30 $HERE/d30.json A A1
cell D-30 $HERE/d30.json B B1
cell D-30 $HERE/d30.json B B2
cell D-30 $HERE/d30.json A A2
cell D-R0 $H/../../rows/X142/X156-scale/specs/R0-den17.json A A1
cell D-R0 $H/../../rows/X142/X156-scale/specs/R0-den17.json A A2
cell D-R0 $H/../../rows/X142/X156-scale/specs/R0-den17.json B B1
echo ALL DONE >> cells.progress
