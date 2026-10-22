#!/bin/bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for job in "treatment_correct foldwise" "outcome_correct foldwise" "c2only pooled" "c2only foldwise" "c2only insample"; do
  set -- $job
  for c in 0 1 2 3; do
   s=$((c*100)); e=$((s+100))
   .venv/bin/python -I /tmp/claude-0/x83/probe.py $1 2000 $s $e $2 /tmp/claude-0/x83/r_${1}_${2}_$c.csv &
  done; wait
done
echo done > /tmp/claude-0/x83/DONE2
