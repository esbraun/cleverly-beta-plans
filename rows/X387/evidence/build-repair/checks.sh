# From the library root, with the locked environment active and source and test paths set.
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 GIT_NO_LAZY_FETCH=1
file=tests/unit/test_level_mean.py
src=src/cleverly/inference/influence.py
ref=docs/technical-reference/inference.md
notes=docs/development/releases.md
case "$1" in
red) python -m pytest -q "$file" --disable-warnings --tb=short -k 'restored_correction or unscaled_saved or private_mean_leverage or point_keeps' ;;
focused) python -m pytest -q "$file" --disable-warnings --tb=short ;;
docs) python -m tests.prose --path "$ref"; python -m tests.prose --path "$notes"; python -m tests.docs_impact --base HEAD --worktree ;;
ruff) ruff check "$src" "$file" && ruff format --check "$src" "$file" "$ref" "$notes" ;;
types) mypy ;;
static) CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit --disable-warnings --tb=short ;;
esac
if test "$1" = lean; then
    python -m pytest -q --disable-warnings --tb=short \
      'tests/unit/test_red_cell_ledger.py::test_a_gated_study_hook_reports_nothing[continuous-time-longitudinal]' \
      'tests/unit/test_red_cell_ledger.py::test_a_failed_probe_row_is_reported[continuous-time-longitudinal]'
fi
