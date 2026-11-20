#!/bin/bash
# K2c-2 pilots (plan 2.2 pair rule): 5 pairs per gated cell, base = main (built-in), cand = K2c head with :glmstar.
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py lasso_default 100000 5 pilot --arms base,cand --case-b lasso_default:glmstar --seed 501      # G1
$PY drive.py lasso_default 10000 5 pilot --arms base,cand --case-b lasso_default:glmstar --seed 503       # N1
$PY drive.py lasso_default:arms=3 100000 5 pilot --arms base,cand --case-b lasso_default:arms=3:glmstar --seed 505 --budget 900  # N3
