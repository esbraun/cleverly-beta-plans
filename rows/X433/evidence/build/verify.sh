#!/usr/bin/env bash
# Start at the library root, with its locked environment and PYTHONPATH.
# First argument is the evidence directory, second is the comparison worktree.
set -eu
evidence=$(realpath "$1")
comparison=$(realpath "$2")
python "$evidence/anchors.py" >"$evidence/anchors.txt"
python -Wignore "$evidence/mutate.py" >"$evidence/mutations.txt"
python "$evidence/freeze.py" >"$evidence/build.txt"
(cd "$comparison"; PYTHONPATH=$PWD/src:$PWD python "$evidence/freeze.py") >"$evidence/base.txt"
python "$evidence/compare.py" >"$evidence/compare.txt"
python "$evidence/protected.py" >"$evidence/protected.txt"
(cd "$comparison"; PYTHONPATH=$PWD/src:$PWD python "$evidence/protected.py") | cmp - "$evidence/protected.txt"
python -Wignore "$evidence/options.py" >"$evidence/options.txt"
python "$evidence/power.py" >"$evidence/power.txt"
