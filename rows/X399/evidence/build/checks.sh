# Start at the parent of the two lean worktrees with the locked environment active.
set -eu
row=plans/rows/X399
ev=$row/evidence/build
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
python "$ev/count.py"
python "$ev/search.py"
python "$ev/evidence.py"
PYTHONPATH=$PWD/base/src:$PWD/base:$PWD/$row/probes python "$ev/evidence.py" base
cmp "$ev/base.txt" "$ev/build.txt"
python -m tests.studies.x399 smoke
python "$ev/branches.py"
files=$(cat "$ev/selected.txt")
body=$PWD/$row/pr-body.md
impact=$PWD/$ev/impact.py
cd tmle
ruff check src scripts tests/unit tests/studies tests/*.py docs
ruff format --check src scripts tests/unit tests/studies tests/*.py docs
mypy
python "$impact" --base HEAD --worktree --body-file "$body"
CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit --ignore=tests/unit/test_canonical_line_endings.py --ignore=tests/unit/test_canonical_runner_parity.py --ignore=tests/unit/test_harness_failures.py --ignore=tests/unit/test_lean_checkout.py
python -m pytest -q --tb=short $files
