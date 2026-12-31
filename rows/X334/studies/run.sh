#!/usr/bin/env bash
# Run shards FIRST to LAST of one X334 study, four at a time. A second start resumes.
#   run.sh SLUG FIRST LAST
# The output is /tmp/x334/<slug>/<shard>/, one log per shard is /tmp/x334-logs/<slug>-<shard>.log,
# and /tmp/x334-logs/<slug>.done appears when every shard has ended well.
set -u
slug=$1 first=$2 last=$3
export slug OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONWARNINGS=ignore PYTHONPATH=src:. PYTHONDONTWRITEBYTECODE=1 PATH=/root/x334-venv/bin:$PATH
cd /home/user/cleverly-tmle || exit 2
[ "$(git rev-parse HEAD)" = d14599928a623e604ed672e0abc268757b14a1b0 ] || { echo "wrong commit"; exit 2; }
[ -z "$(git status --porcelain)" ] || { echo "the tree is not clean"; exit 2; }
mkdir -p /tmp/x334 /tmp/x334-logs; rm -f "/tmp/x334-logs/$slug.done"
one() {
  [ -e "/tmp/x334/$slug/$1/ended" ] && { echo "shard $1 had ended"; return 0; }
  for try in 1 2; do
    python -m tests.studies.x334_driver "$slug" /tmp/x334 --shard "$1" >> "/tmp/x334-logs/$slug-$1.log" 2>&1 \
      && { touch "/tmp/x334/$slug/$1/ended"; echo "shard $1 ended $(date -u +%H:%M)"; return 0; }
  done
  echo "shard $1 FAILED"; return 1
}
export -f one
if seq "$first" "$last" | xargs -P 4 -I{} bash -c 'one {}'; then touch "/tmp/x334-logs/$slug.done"; echo "all shards ended"; else echo "a shard failed"; exit 1; fi
