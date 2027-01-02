# Run from the lean library checkout with its source and tests importable.
export CLEVERLY_TEST_TIER=static
python -m pytest -q --disable-warnings --tb=short tests/unit
unset CLEVERLY_TEST_TIER
ruff check --extend-exclude tests/canonical .
ruff format --check --extend-exclude tests/canonical .
mypy
python -m pytest -q --disable-warnings --tb=short $(cat ../plans/rows/X438/evidence/build/run-order.txt)
