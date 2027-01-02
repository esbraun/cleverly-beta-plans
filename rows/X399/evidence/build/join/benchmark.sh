# Both roots are lean. The Python environment and number of threads are identical.
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for tree in main tmle; do
    git -C "$tree" rev-parse HEAD
    PYTHONPATH="$PWD/$tree/src:$PWD/$tree" python "$(dirname "$0")/benchmark.py"
done
