#!/usr/bin/env bash
# Run from the library root with the locked dev environment active.
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 POLARS_MAX_THREADS=1 PYTHONHASHSEED=0
export PYTHONPATH="$PWD/src:$PWD"
case "$1" in
  0) files=(continuous_longitudinal_memory);;
  1) files=(continuous_survival_memory);;
  2) files=(riesz_memory_guard);;
  3) files=(longitudinal_memory_guard longitudinal_memory_guard_drift longitudinal_memory_guard_joint longitudinal_memory_guard_pooled longitudinal_record_memory);;
  4) files=(point_memory_guard);;
  5) files=(ctmle_search_memory structural_memory_guard survival_ctmle_memory_guard survival_memory targeting_curve_memory memory_budget);;
  6) files=(sweep_coverage projection_units drtmle_projection_coding score_silent_cells);;
  7) files=(estimator_invariances);;
  *) exit 2;;
esac
args=()
for file in "${files[@]}"; do args+=("tests/unit/test_$file.py"); done
python -m pytest -v --tb=short -rfXx "${args[@]}"
