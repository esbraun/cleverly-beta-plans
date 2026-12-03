#!/usr/bin/env bash
# X139 plan 5.2: every performance cell, sequentially, resumable (finished runs are skipped).
# Usage: run_all.sh <base tree> <candidate tree> <out dir>
set -u
BASE=$1; CAND=$2; OUT=$3
HERE=$(cd "$(dirname "$0")" && pwd)
PY=${PY:-python}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
pair() { $PY "$HERE/perf.py" pair "$@" --base "$BASE" --cand "$CAND" --dir "$OUT"; }
one() { # cell n q jobs tag
  local f="$OUT/$1_$2_$3_j$4_cand_$5.json"
  [ -e "$f" ] || (cd "$CAND" && PYTHONPATH="$CAND/src" timeout 1800 $PY "$HERE/perf.py" one "$1" --n "$2" --q "$3" --jobs "$4" --out "$f" ${6:-}) || echo "{\"censored_at_seconds\": 1800}" > "$f"
}
pair K1 --n 20000 --q 101 --runs 5
pair K1 --n 5000 --q 301 --runs 5
pair K1 --n 100000 --q 201 --runs 3
pair K2 --n 100000 --q 1 --runs 5 --timeout 60
pair K2 --n 1000 --q 5 --runs 5 --timeout 60
pair K3 --n 2000 --q 50 --runs 5
for r in 0 1 2; do one K5 10000 50 1 $r; one K5 10000 50 4 $r; done
one K1b 300000 501 1 0
one K1b 1000000 101 1 0
one K1b 300000 501 1 trace --trace
echo ALLDONE
