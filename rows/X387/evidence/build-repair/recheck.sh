# From either checkout root with the corresponding source and test paths active.
# Pass the evidence directory as the first argument and base or tmle as the second.
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$1/compare.py" >"$1/$2.jsonl"
if test "$2" = tmle; then
    python "$1/check.py"
fi
