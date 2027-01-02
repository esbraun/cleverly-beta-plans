set -eu
python -m pytest -q --tb=short --disable-warnings -p no:cacheprovider tests/unit/test_level_bound.py
python -m ruff check --no-cache tests/unit/test_level_bound.py
python -m ruff format --check --no-cache tests/unit/test_level_bound.py
