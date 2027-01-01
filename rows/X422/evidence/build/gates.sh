# Execute from the library root. Run each line separately for independent exit statuses.
ruff check .
ruff format --check .
mypy
CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit
