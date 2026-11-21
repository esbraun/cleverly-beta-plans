#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
C=/home/user/cleverly-beta-plans/rows/X106/K2/evidence/k2d-accept/child.py
PY=/home/user/cleverly-tmle/.venv/bin/python
OUT=/tmp/claude-0/glmdrop/digests.jsonl
: > $OUT
for spec in lasso_default:100000 lasso_default:p=20:20000 derivative_cv:20000 lasso_default:arms=3:20000 lasso_default:weighted:20000 derivative:20000 lasso:20000 lasso_default:patience:20000 lasso_default:weights_missing:20000; do
  n=${spec##*:}; case=${spec%:*}
  for arm in /tmp/claude-0/wt_main /home/user/cleverly-tmle; do
    r=$(PYTHONPATH=$arm/src $PY $C $arm $case $n | grep -E '"event": "(result|identity|refused)"' | tr '\n' ' ')
    echo "{\"case\": \"$case\", \"n\": $n, \"arm\": \"$arm\", \"lines\": $(python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$r")}" >> $OUT
  done
done
echo DONE >> $OUT
