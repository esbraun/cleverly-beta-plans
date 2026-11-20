#!/bin/bash
# Clean rerun of G1 and N1 (declared 2026-11-19 before the rerun): the first G1 and N1 pairs
# (seeds 511, 513) overlapped with niced pytest runs on this 4-core container. These pairs are
# the acceptance pairs for G1 and N1; the first ones are reported as overlapped.
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py lasso_default 100000 7 accept2 --arms base,cand --case-b lasso_default:glmstar --seed 531   # G1
$PY drive.py lasso_default 10000 7 accept2 --arms base,cand --case-b lasso_default:glmstar --seed 533    # N1
echo DONE
