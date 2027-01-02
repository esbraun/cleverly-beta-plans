# Start at the library root with the lock environment on PATH.
export PYTEST_ADDOPTS="-n 0" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
CLEVERLY_TEST_TIER=static pytest -q -n 0 --dist loadgroup tests/unit
ruff check --extend-exclude tests/canonical .
ruff format --check --extend-exclude tests/canonical .
mypy
# With the scripts folder as the first argument
python "$1/selection.py" > "$1/selection.txt"
pytest -q --tb=short --durations=12 $(awk '$1=="near"{print $2}' "$1/selection.txt")
# The preceding run was shortened after 213 passes. The focused run follows.
pytest -q --tb=short --durations=10 tests/unit/test_parametric_gformula.py tests/unit/test_longitudinal_mixed_node_sites.py tests/unit/test_longitudinal_memory_guard.py
