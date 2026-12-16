#!/bin/bash
# X143 part 5 gate, plan-part3.md section 7 ("Part 5 cells (C11, C12), fixed now").
# Current cleverly-tmle origin/main in a pinned detached checkout, default threads, nothing else
# running.  Each process is fresh.
#   gate5.sh fits [kinds]         R0 (100k x 100) and 30k x 100 fits, cold + 3 warm, pickled
#   gate5.sh cell <cell> <kind>   for n in 100k, 30k: a timing process (cold + 3 warm) and a
#                                 memory process (warm-up on the 2k fit of the same kind, one call)
H=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
S=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad
D=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X143/evidence/part5
W=$S/p5/main
F=$S/p5/fits
PY=/home/user/cleverly-tmle/.venv/bin/python
export PYTHONPATH=$W/src:$H:$D
cd $H
echo "cleverly-tmle $(git -C $W rev-parse HEAD) dirty=$(git -C $W status --porcelain | wc -l) nproc=$(nproc) $(date -u +%FT%TZ)"
sha256sum $D/p5_gate.py $D/p5_law.py
if [ "$1" = fits ]; then
  for n in 100000 30000; do
    for kind in ${2:-ate mtp vec}; do
      echo "== fit $kind $n load $(cut -d' ' -f1-3 /proc/loadavg) $(date -u +%H:%M:%S)"
      $PY $D/p5_gate.py fit $kind $n 3 $F/${kind}_$((n / 1000))k.pkl 2>&1 | grep -E '^(\{|FIT)'
    done
  done
  sha256sum $F/*_100k.pkl $F/*_30k.pkl $F/*_2k.pkl
elif [ "$1" = cell ]; then
  cell=$2; kind=$3
  for n in 100 30; do
    p=$F/${kind}_${n}k.pkl
    sha256sum $p
    echo "== $cell ${n}k timing load $(cut -d' ' -f1-3 /proc/loadavg) $(date -u +%H:%M:%S)"
    $PY $D/p5_gate.py call $p $cell 3 2>&1 | grep -E '^(\{|SUMMARY)' | sed 's/"refit_each_s": \[[^]]*\], //'
    echo "== $cell ${n}k memory load $(cut -d' ' -f1-3 /proc/loadavg) $(date -u +%H:%M:%S)"
    P5_WARMUP=$F/${kind}_2k.pkl $PY $D/p5_gate.py call $p $cell 0 2>&1 | grep -E '^(\{|SUMMARY)' | sed 's/"refit_each_s": \[[^]]*\], //'
  done
fi
echo "DONE $(git -C $W rev-parse HEAD) dirty=$(git -C $W status --porcelain | wc -l) $(date -u +%H:%M:%S)"
