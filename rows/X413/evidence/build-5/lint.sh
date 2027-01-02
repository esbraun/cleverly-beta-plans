set -eu
cd tmle
files=$(git diff --name-only HEAD -- src tests/unit | grep '\.py$')
ruff check --fix --select I,F401 $files
ruff format $files
