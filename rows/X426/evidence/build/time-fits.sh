# Use the locked interpreter. mainbench/src contains the source at 3fc04a60b.
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for tree in mainbench tmle tmle mainbench mainbench tmle; do
    echo "$tree"
    PYTHONPATH="$PWD/$tree/src" python -B plans/rows/X426/evidence/build/benchmark.py
done
