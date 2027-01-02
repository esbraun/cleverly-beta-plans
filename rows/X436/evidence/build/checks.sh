# Run in the library with the source tree and repository root on PYTHONPATH.
ruff check .
ruff format --check .
mypy
CLEVERLY_TEST_TIER=static pytest -q -n 0 tests/unit --tb=short
pytest -q tests/unit/test_positive_observations.py tests/unit/test_replicate_weights.py::test_t18_jk1_refits_are_the_deletion_refits --tb=short
