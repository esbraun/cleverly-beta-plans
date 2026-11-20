#!/bin/bash
# K2c-2 acceptance (pair counts from pilot.sh: 7 each), G2 and descriptive cells.
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py lasso_default 100000 7 accept --arms base,cand --case-b lasso_default:glmstar --seed 511      # G1
$PY drive.py lasso_default 10000 7 accept --arms base,cand --case-b lasso_default:glmstar --seed 513       # N1
$PY drive.py lasso_default:arms=3 100000 7 accept --arms base,cand --case-b lasso_default:arms=3:glmstar --seed 515 --budget 900  # N3
PYTHONPATH=/tmp/claude-0/wtk2c/cand/src $PY g2.py 20 10 517 > g2.log                                        # G2
$PY drive.py derivative_cv 100000 3 desc --arms base,cand --case-b derivative_cv:glmstar --seed 521 --budget 900
$PY drive.py lasso_default:weighted 100000 3 desc --arms base,cand --case-b lasso_default:weighted:glmstar --seed 523
$PY drive.py lasso_default:p=50 10000 3 desc --arms base,cand --case-b lasso_default:p=50:glmstar --seed 525 --budget 900
