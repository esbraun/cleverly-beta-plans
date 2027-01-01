# Run from the directory above the checkouts, after activating the locked environment.
# ROW_DIR is relative to this directory. Each suite runs in one process.
set -u
e="$ROW_DIR/evidence/build"
export RAYON_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 POLARS_MAX_THREADS=1 MPLBACKEND=Agg
export PYTHONDONTWRITEBYTECODE=1 GIT_NO_LAZY_FETCH=1 UV_OFFLINE=1 PIP_NO_INDEX=1
cd tmle
export PYTHONPATH=src:.
python "../$e/selection.py"
CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short --durations=12 tests/unit
. "../$e/tools.sh"
for group in core guards close; do
    python -m pytest -q --tb=short --durations=12 $(cat "../$e/$group.list")
done
