# Run from the patched library root in its locked Python 3.13 development environment.
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$PWD/src:$PWD"
folder=$(dirname "$0")
mapfile -t cases < <(awk -v shard="$1" '$1==shard {print $2}' "$folder/remaining.txt")
test "${#cases[@]}" -gt 0
python -m pytest -q --durations=10 "${cases[@]}"
