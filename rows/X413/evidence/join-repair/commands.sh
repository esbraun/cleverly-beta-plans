# Run from the joined library checkout with the evidence directory passed as $1.
# Each comparison checkout uses its own src and root.
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD/src:$PWD"
python -W ignore "$1/policy.py"
python "$1/check.py" sweep
python "$1/check.py" replay
python "$1/readers.py"
