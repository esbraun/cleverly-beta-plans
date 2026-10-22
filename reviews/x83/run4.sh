#!/bin/bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for m in pooled foldwise insample; do
  for c in 0 1 2 3; do
   s=$((c*50)); e=$((s+50))
   .venv/bin/python -I /tmp/claude-0/x83/probe.py treatment_correct 8000 $s $e $m /tmp/claude-0/x83/n8k_tc_${m}_$c.csv &
  done; wait
done
echo done > /tmp/claude-0/x83/DONE4
