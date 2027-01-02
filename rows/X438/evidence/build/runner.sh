set -eu
# Run in the lean checkout with the locked development environment active.
export PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1
export PYTHONPATH=src:.
shard=${1:?shard 0 to 7}
case "$shard" in [0-7]) ;; *) exit 2;; esac
mapfile -t files < <(awk -v s="$shard" '(NR-1)%8==s' ../plans/rows/X438/evidence/build/run-order.txt)
python -m pytest -q --tb=short --disable-warnings "${files[@]}"
