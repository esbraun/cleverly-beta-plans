#!/bin/bash
# K2d pilots (plan 2.2 pair rule, plan rev 3.1 "Acceptance cells"): 5 pairs per gated cell,
# base = main 4fca3008 (old built-in solver), cand = the reviewed K2d head (new built-in solver).
# Nothing else may run on the container while this runs.
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py lasso_default 100000 5 pilot --arms base,cand --seed 601              # P1
$PY drive.py lasso_default:p=20 100000 5 pilot --arms base,cand --seed 603         # P2
$PY drive.py derivative_cv 100000 5 pilot --arms base,cand --seed 605              # P3
$PY drive.py lasso_default 10000 5 pilot --arms base,cand --seed 607               # N1
$PY drive.py lasso_default:p=50 100000 5 pilot --arms base,cand --seed 609 --budget 900   # N2
echo DONE
