# Run from the library root with the locked environment on PATH.
# Point evidence at this evidence directory. Run check.py from both trees.
set -eu
export PYTHONPATH="$PWD/src:$PWD" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTEST_XDIST_AUTO_NUM_WORKERS=1 POLARS_MAX_THREADS=1 RAYON_NUM_THREADS=1
export PYTEST_ADDOPTS="-p no:cacheprovider --tb=line --disable-warnings"
testfile=tests/unit/test_bootstrap_fast_path.py
sourcefile=src/cleverly/longitudinal/frequency.py
python "$evidence/check.py"
if [ "${1:-}" = base ]; then exit; fi
python "$evidence/compare.py"
python "$evidence/mutate.py" && exit 1
python -m pytest -q "$testfile" tests/unit/test_policy_ratio_interval.py::test_complete_transform
CLEVERLY_TEST_TIER=static python -m pytest -q -n auto --dist loadgroup tests/unit || echo 'Compare failures individually on BASE'
ruff check .
ruff format --check .
python -m mypy "$sourcefile" "$testfile"
