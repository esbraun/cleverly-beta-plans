#!/bin/bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for sc in treatment_correct outcome_correct; do
 for m in pooled nested insample; do
  for c in 0 1 2 3; do
   s=$((c*100)); e=$((s+100))
   .venv/bin/python -I /tmp/claude-0/x83/probe.py $sc 2000 $s $e $m /tmp/claude-0/x83/r_${sc}_${m}_$c.csv &
  done; wait
 done
done
echo done > /tmp/claude-0/x83/DONE
