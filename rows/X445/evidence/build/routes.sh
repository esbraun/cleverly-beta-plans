#!/usr/bin/env bash
# Run from the library root with the build evidence directory as the second argument.
set -eu
index=$1
evidence=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=1
export PYTHONPATH=src:.
mapfile -t selected < "$evidence/selected.txt"
mapfile -t excluded < "$evidence/exclusions.txt"
args=()
for case_id in "${excluded[@]}"; do args+=("--deselect=$case_id"); done
((index>=5 && index<=30))
python -m pytest -q --tb=short "${selected[index-1]}" "${args[@]}"
