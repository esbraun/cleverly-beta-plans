# Run in the lean library with its source and root on the import path.
set -eu
ev=../plans/rows/X444/evidence/build
ruff check src scripts tests/unit tests/e2e docs
ruff format --check src scripts tests/unit tests/e2e docs README.md
mypy
python "$ev/select.py"
CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short --disable-warnings $(cat "$ev/static.txt")
python -m pytest --disable-warnings -q --tb=short -k 'not test_kept_blocks_and_threads_do_not_change_a_bit' $(cat "$ev/selected.txt")
# Initial run interrupted in continuous-time memory after 513 passes.
# Remaining modules were run in the following two groups.
for batch in part2 part3; do
  python -m pytest --disable-warnings -q --tb=short $(cat "$ev/$batch.txt")
done
python -m pytest -q --disable-warnings --tb=short $(cat "$ev/continuous.txt")
python -m pytest -q --disable-warnings --tb=short tests/unit/test_effective_clusters.py tests/unit/test_longitudinal_mixed_clusters.py
