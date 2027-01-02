# Run from the library root, with the evidence directory as argument and the locked environment active.
# Set PYTHONPATH to this checkout's src and root. Use one numerical thread and PYTHONHASHSEED=0.
set -eu
e=$1
(cd ../base && bash "$e/anchors.sh")
python "$e/mutate.py"
python -m pytest -q --disable-warnings tests/unit/test_level_bound.py tests/unit/test_constant_level.py -k 'stored_pair or hazard or subnormal_level or tiny_spacing or signed_level or valid_unrestored'
bash "$e/both.sh" "$e" compare
bash "$e/both.sh" "$e" unchanged
python "$e/options.py"
python "$e/bootstrap.py"
python "$e/panel.py"
python -m tests.docs_impact --worktree --body-file "$e/body.md"
python -m tests.prose --path docs/technical-reference/inference.md
python -m tests.prose --path docs/development/releases.md
python "$e/docs.py" ../site
ruff check . --exclude tests/canonical
ruff format --check . --exclude tests/canonical
mypy
CLEVERLY_TEST_TIER=static python -m pytest -q -n 0 --dist loadgroup --disable-warnings tests/unit
python "$e/selection.py"
python "$e/remainder.py"
bash "$e/routes.sh" "$e/selected.txt"
# Failure comparison from the library root, independently of the static exit status above.
(cd ../base
 export PYTHONPATH="$PWD/src:$PWD"
 CLEVERLY_TEST_TIER=static python -m pytest -q --disable-warnings $(cat "$e/static-failures.txt") || test $? = 1
 python "$e/docs.py" ../base-site dummy)
