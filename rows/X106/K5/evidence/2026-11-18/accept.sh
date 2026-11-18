#!/bin/bash
# Plan rev 2.2 acceptance and descriptive cells (candidate 1b8694a, baseline 70ccd44).
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
$D default2 100000 7 accept --arms base,cand --seed 511          # A1, A2, N2
$D default5 100000 8 accept --arms base,cand --seed 513          # A3
$D default2 10000 24 accept --arms base,cand --seed 515          # N1
$D bspline 100000 3 descr --arms base,cand --seed 517            # N3 timing, descriptive
$D fixed 100000 3 descr --arms base,cand --seed 519              # N4 timing, descriptive
$D bspline+count 100000 1 count --arms base,cand --seed 518      # N3 counts
$D fixed+count 100000 1 count --arms base,cand --seed 518        # N4 counts
$D default2 300000 3 descr --arms base,cand --seed 521 --budget 600   # D1
$D wide 100000 3 descr --arms base,cand --seed 522               # D2
$D logratio 100000 3 descr --arms base,cand --seed 523
$D folds10 100000 3 descr --arms base,cand --seed 524
$D widetensor 200000 3 descr --arms base,cand --seed 525 --budget 600
$D rule 100000 3 descr --arms base,cand --seed 526 --budget 300  # D3
$D default2 1000000 7 accept --arms base,cand --seed 520 --budget 600  # N5
echo ACCEPTDONE
