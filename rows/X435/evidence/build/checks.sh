# Run from the library root in the locked environment, with evidence directory as argument.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 POLARS_MAX_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONPATH=src:. GIT_NO_LAZY_FETCH=1
export PYTEST_ADDOPTS='-p no:cacheprovider --tb=short'
e=$1
python "$e/keys.py"
python "$e/isolation.py"
python "$e/mutate.py"
python "$e/case.py"
python "$e/scan.py"
python -m tests.docs_impact --worktree
python -m pytest -q tests/unit/test_missingness_tilt_targeted.py
ruff check .
ruff format --check .
mypy
python -m pytest -q $(cat "$e/near.txt")
CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit -k 'not test_paired_studies_share_their_samples'
