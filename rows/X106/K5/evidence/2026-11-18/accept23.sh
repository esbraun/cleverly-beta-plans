#!/bin/bash
# Plan rev 2.3 cells N3m and N4m (candidate 1b8694a, baseline 70ccd44), after the acceptance review.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
$D bspline 100000 7 accept23 --arms base,cand --seed 541   # N3m
$D fixed 100000 7 accept23 --arms base,cand --seed 543     # N4m
