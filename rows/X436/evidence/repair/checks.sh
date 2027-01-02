ruff check .
ruff format --check .
mypy src
CLEVERLY_TEST_TIER=static pytest -q -n 0 tests/unit --tb=short --disable-warnings
