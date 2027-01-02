# Run after saving pytest output as static.log in the parent of the two trees.
mapfile -t failed < <(awk '/^FAILED /{print $2}' static.log)
test "${#failed[@]}" -eq 2 || exit 1
cd base
PYTHONPATH=$PWD/src:$PWD python -m pytest -q --tb=short "${failed[@]}"
