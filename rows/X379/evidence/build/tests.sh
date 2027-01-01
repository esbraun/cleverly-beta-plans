# Run in the common parent, after select.sh from the library root.
cd tmle
export PYTHONPATH="$PWD/src:$PWD" PYTEST_ADDOPTS="-p no:cacheprovider"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1
CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit --tb=short
mypy
python -m pytest -q --tb=short --durations=10 $(grep -E '/test_(oat_|parametric_|point_memory|ctmle_search_memory|ep_)' ../selected) $(grep -vE '/test_(oat_|parametric_|point_memory|ctmle_search_memory|ep_)' ../selected)
