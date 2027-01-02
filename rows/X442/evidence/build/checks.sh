# Run from the library root with the environment active. Skip broad artifact walks.
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=2
export PYTHONHASHSEED=0 PYTHONPATH="$PWD/src:$PWD"
export MYPY_CACHE_DIR="$PWD/../types" RUFF_CACHE_DIR="$PWD/../ruff-cache"
export PYTEST_ADDOPTS="-o cache_dir=${PWD%/*}/pytest-cache"
static_files=$(python - <<'PY'
from tests.tiers import tier_of
from pathlib import Path
skip = set("canonical_line_endings canonical_runner_parity harness_failures lean_checkout documentation_links documentation_prose planned_fits_sites study_seed_roots beta_quantile_sites docs_map".split())
for p in sorted(Path("tests/unit").glob("test_*.py")):
    if tier_of(p)=="static" and p.stem[5:] not in skip:
        print(p)
PY
)
echo "$static_files" >../static-files
CLEVERLY_TEST_TIER=static pytest -q --tb=short $static_files >../static.log 2>&1
echo "static $?"
ruff check . --extend-exclude tests/canonical >../lint.log 2>&1
echo "lint $?"
ruff format --check . --extend-exclude tests/canonical >../format.log 2>&1
echo "format $?"
mypy >../types.log 2>&1
echo "types $?"
