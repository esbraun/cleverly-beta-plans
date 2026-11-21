#!/bin/bash
# K2d acceptance pairs (plan rev 3.1 "Acceptance cells"), declared 2026-11-20 after the pilots
# (pilot.log): 7 pairs each for P1, P2 and N1 (the 2.2 pair rule from the pilots), 7 for N2.
# P3's pilot (2.85x, lower bound 2.61) is below its declared threshold of 3.60, so P3 cannot pass;
# its 7 pairs are run and reported against 3.60 as a missed primary claim, now descriptive.
# G3: five pairs of glmstar against the new built-in solver on the K2d head. Descriptive: one pair
# each of three-arm lasso at 100k and lasso_default at 300k and 1m. Nothing else may run.
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py lasso_default 100000 7 accept --arms base,cand --seed 611               # P1
$PY drive.py lasso_default:p=20 100000 7 accept --arms base,cand --seed 613          # P2
$PY drive.py derivative_cv 100000 7 accept --arms base,cand --seed 615               # P3
$PY drive.py lasso_default 10000 7 accept --arms base,cand --seed 617                # N1
$PY drive.py lasso_default:p=50 100000 7 accept --arms base,cand --seed 619 --budget 900   # N2
$PY drive.py lasso_default 100000 5 accept --arms cand,cand2 --case-b lasso_default:glmstar --same-head --seed 621  # G3
$PY drive.py lasso_default:arms=3 100000 1 accept --arms base,cand --seed 623 --budget 1800   # descriptive
$PY drive.py lasso_default 300000 1 accept --arms base,cand --seed 625 --budget 1800          # descriptive
$PY drive.py lasso_default 1000000 1 accept --arms base,cand --seed 627 --budget 3600         # descriptive
echo DONE
