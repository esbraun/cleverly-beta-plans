#!/bin/bash
# allroutes.sh <library src> <output>: every case of routes.py, four at a time
export PYTHONPATH=$1:. OMP_NUM_THREADS=1; T=$(mktemp -d)
printf '%s\n' rule crossfit repeats weights+clusters isotonic static stochastic bootstrap "last only" "late covariate" policy_weighted "rare Q at 1 only" SDR "stored rmst" |
  xargs -d '\n' -P4 -I{} sh -c '/home/user/cleverly-tmle/.venv/bin/python routes.py "{}" > "'$T'/{}" 2>&1'
cat $T/* > $2; rm -r $T
