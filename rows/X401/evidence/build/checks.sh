set -u
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTEST_ADDOPTS="--disable-warnings --tb=short"
case "$1" in
static) CLEVERLY_TEST_TIER=static python -m pytest -q -n 0 tests/unit ;;
level) python -m pytest -q tests/unit/test_constant_level.py -k 'not whole_family and not level_pair_reader' ;;
first|second) python -m pytest -q $(cat "$(dirname "$0")/$1.txt") ;;
guards) python -m pytest -q tests/unit/test_projection_guard.py tests/unit/test_simultaneous_cells.py::test_constant_nodes_cost_only_the_band -k 'not panel_limits_use_the_new_reference and not independent_blip_rows' ;;
lint) ruff check --extend-exclude tests/canonical . && ruff format --check --extend-exclude tests/canonical . && mypy ;;
esac
