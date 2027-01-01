# From the library root. Pass a zero-based shard index in 0..3.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD/src:$PWD"
shard=${1:?choose a shard from 0 to 3}
mapfile -t batch < <(awk -v j="$shard" '(NR-1)%4==j' ../remaining)
python -m pytest -q --tb=short "${batch[@]}"
