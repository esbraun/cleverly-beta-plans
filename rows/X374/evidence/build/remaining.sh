# Run one numbered shard in the library checkout using the locked development environment.
set -eu
export PYTHONPATH=src:. PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 POLARS_MAX_THREADS=1
case "$1" in
  1) module=drtmle_projection_coding ;;
  2) module=longitudinal_score_label ;;
  3) module=score_check_units ;;
  *) exit 2 ;;
esac
python -m pytest -q --tb=short --durations=12 "tests/unit/test_${module}.py"
