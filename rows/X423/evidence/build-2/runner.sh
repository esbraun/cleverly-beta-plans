# Google only. Run one shard per invocation in the common checkout parent.
# Hold the test fixtures and their seeds fixed, with one numerical thread.
set -eu
E=plans/rows/X423/evidence/build-2
tree=${2:-tmle}
export PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$PWD/$tree/src:$PWD/$tree"
file=$(awk '$1=="nearest" || $1=="direct" || $1=="guards"{print $2}' "$E/selection.txt" | sed -n "${1}p")
test -n "$file"
cd "$tree"
exec python -m pytest -q --tb=short "$file"
