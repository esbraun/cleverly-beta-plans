# From the paired parent directory, with Python 3.13 on PATH.
set -e
export MPLBACKEND=Agg PYTHONHASHSEED=7 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
E=plans/rows/X414/evidence/build
for side in base tmle; do
  (
    cd "$side"
    export PYTHONPATH="$PWD/src:$PWD"
    git rev-parse HEAD
    time python ../plans/rows/X414/probes/replay.py ../"$E"/"$side".jsonl --shard 0 --shards 253 --random 0
  )
done
cd tmle
export PYTHONPATH="$PWD/src:$PWD"
python ../plans/rows/X414/probes/replay.py ../"$E"/tmle.jsonl --against ../"$E"/base.jsonl --shard 0 --shards 253 --random 0
