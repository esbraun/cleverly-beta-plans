set -eu
mapfile -t failures < <(awk '/^FAILED tests\/unit\// {print $2}' "$1")
if (("${#failures[@]}")); then
 cd base
 PYTHONPATH="$PWD/src:$PWD" python -m pytest -q --tb=short --disable-warnings "${failures[@]}"
fi
