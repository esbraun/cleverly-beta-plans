#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /tmp/claude-0/fix9-plan
P=/home/user/cleverly-tmle/.venv/bin/python
: > cmds9.txt
for cfg in "none step 1" "none mm 1" "hybrid mm 1" "refined mm 1" "hybrid mm 2"; do
  set -- $cfg
  for route in hgb:default interacted:default; do
    for t in 0 1; do
      echo "FIX9_PATCH=1 FIX9_GRID=$1 FIX9_REPR=$2 WF=$3 $P repro2.py $route 2000 2 $t | sed s/mmin/wf$3_mmin/" >> cmds9.txt
      echo "FIX9_PATCH=1 FIX9_GRID=$1 FIX9_REPR=$2 WF=$3 $P repro2.py $route 20000 1 $t | sed s/mmin/wf$3_mmin/" >> cmds9.txt
    done
  done
done
xargs -P 3 -I{} bash -c "{}" < cmds9.txt > repro9.jsonl 2> repro9.err
echo "exit $?" >> repro9.err
