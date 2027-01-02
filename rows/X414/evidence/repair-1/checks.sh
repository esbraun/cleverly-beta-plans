# Run from the candidate with the locked development environment active.
set -u
here=$(dirname "$0")
export RAYON_NUM_THREADS=1
export CLEVERLY_TEST_TIER=static
pytest -q tests/unit/test_docs*.py tests/unit/test_documentation*.py tests/unit/test_method_evidence_pages.py >../docs-static.log 2>&1
ruff format --check . >../format-final.log 2>&1
ruff check . >../lint-final.log 2>&1
python "$here/docs.py" e98d92e12d9b859125d25f525bddb231b47c154a >../prose-final.log 2>&1
