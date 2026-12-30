#!/bin/bash
# runloop.sh <shard> <last snapshot number>: draw with one CPU per worker, snapshot every 30 minutes, then "final". Called by vmrun.sh and resume.sh.
i=$1; k=$2; cd ~/cleverly-tmle || exit 1; O=~/x310-out
export PYTHONPATH=src:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
me=$bucket/$(hostname -s)
say() { echo "$(date -u +%FT%TZ) $*" >> ~/state.log; }
snap() { # label
  (cd $O && { ls run.json done.json 2>/dev/null; find chunks -name '*.parquet' | sort; } > ~/list.$1 && tar -czf ~/$1.tgz -T ~/list.$1) &&
  (cd ~ && sha256sum $1.tgz > $1.sha256 && cp x310.log $1.log && cp state.log $1.state &&
   gcloud storage cp $1.tgz $1.sha256 $1.log $1.state "$me/$1/" --if-generation-match=0 > /dev/null 2>&1) &&
  { say "snap $1 files=$(wc -l < ~/list.$1)"; rm -f ~/$1.tgz; } || say "SNAPFAIL $1"; }
[ "$3" = only ] && { snap ${4:-pre}; exit 0; }
say "draw start"
taskset -c 0 .venv/bin/python -m tests.studies.two_fold_run draw --cells blip:ad --look 2 --reading ~/reading.json --shard $i/15 --output $O --jobs 8 >> ~/x310.log 2>&1 &
p=$!
for t in 1 2 3 4 5 6; do sleep 15; n=0; for w in $(pgrep -P $p); do taskset -acp $n $w > /dev/null 2>&1; n=$((n+1)); done; [ $n = 8 ] && break; done; say "pinned workers $n"
while kill -0 $p 2>/dev/null; do
  for _ in $(seq 180); do sleep 10; kill -0 $p 2>/dev/null || break; done
  kill -0 $p 2>/dev/null && { k=$((k+1)); snap $(printf 'm%02d' $k); }
done
wait $p; rc=$?; say "draw exit rc=$rc"
snap final; echo $rc > ~/done.rc; say "all done"
