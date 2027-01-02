cd tmle
export RAYON_NUM_THREADS=1
ruff check . > ../lint.log 2>&1
ruff format --check . > ../format.log 2>&1
mypy > ../mypy.log 2>&1
python "../$1/docs.py" > ../sphinx.log 2>&1
