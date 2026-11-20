#!/bin/bash
# J2d rev 11d: the complete registered-cell probe.  Every directory in tests/canonical/, with the hook
# (records each guarded fit, runs the real guard, skips a shape after two records), an isolated cache,
# 4 studies at a time, 20 minutes each.  Output: cells-all.jsonl, cellsall.log (one line per study).
HERE=$(cd "$(dirname "$0")" && pwd)
WT=${J2D_WT:-/tmp/claude-0/wt_j2d}
P=/home/user/cleverly-tmle/.venv/bin/python
export J2D_CELLS_OUT=$HERE/cells-all.jsonl J2D_CELLS_MAX=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export HOME=/tmp/claude-0/scratch/home-j2d XDG_CACHE_HOME=/tmp/claude-0/scratch/home-j2d/.cache
mkdir -p $XDG_CACHE_HOME
one() {
  s=$1; d=$WT/tests/canonical/$s; OUT=/tmp/claude-0/scratch/cellsall/$s; mkdir -p $OUT
  extra=""; grep -q "Reference(\|reference=" $d/regenerate.py && extra="--skip-reference"
  reps=2; pre=$(grep -o "reference_replicates" -r $WT/tests/studies/canonical_$s.py $d/regenerate.py 2>/dev/null | head -1); [ -n "$pre" ] && reps=100
  cd $WT
  J2D_STUDY=$s PYTHONPATH=$HERE/hook:$WT/src:$WT timeout 1200 $P -m tests.canonical.$s.regenerate --replicates $reps --jobs 1 --skip-properties --primary-only --allow-failures --output $OUT $extra > $OUT/log 2>&1
  rc=$?
  if [ $rc -ne 0 ] && grep -q "skip-reference" $OUT/log && [ -n "$extra" ]; then
    J2D_STUDY=$s PYTHONPATH=$HERE/hook:$WT/src:$WT timeout 1200 $P -m tests.canonical.$s.regenerate --replicates $reps --jobs 1 --skip-properties --primary-only --allow-failures --output $OUT > $OUT/log 2>&1; rc=$?
  fi
  echo "$s exit $rc rows $(grep -c "\"study\": \"$s\"" $J2D_CELLS_OUT 2>/dev/null) refusals $(grep -c 'LongitudinalMemoryError' $OUT/log)"
}
export -f one; export HERE WT P
# resume: skip what the log already lists; only directories with a regenerate.py
for s in $(ls $WT/tests/canonical); do [ -f $WT/tests/canonical/$s/regenerate.py ] || continue; grep -q "^$s exit" $HERE/cellsall.log 2>/dev/null || echo $s; done | xargs -P 4 -I{} bash -c 'one {}' >> $HERE/cellsall.log 2>&1
echo done >> $HERE/cellsall.log
