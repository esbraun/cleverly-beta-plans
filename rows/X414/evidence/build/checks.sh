# Run from the candidate root with the locked environment active.
export RAYON_NUM_THREADS=1
CLEVERLY_TEST_TIER=static pytest -q tests/unit --ignore=tests/unit/test_canonical_runner_parity.py --ignore=tests/unit/test_canonical_line_endings.py --ignore=tests/unit/test_lean_checkout.py --ignore=tests/unit/test_study_seed_roots.py >../static.log 2>&1
ruff check src tests/unit tests/studies scripts >../lint.log 2>&1
ruff format --check docs src tests/unit tests/studies scripts >../format.log 2>&1
mypy >../types.log 2>&1
