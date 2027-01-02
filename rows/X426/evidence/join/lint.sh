cd tmle
export RAYON_NUM_THREADS=1
ruff check --exclude tests/canonical .
ruff format --check --exclude tests/canonical .
mypy src
