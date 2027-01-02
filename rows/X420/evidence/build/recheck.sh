set -eu
mapfile -t failures < "$1"
if [ "${#failures[@]}" -gt 0 ]; then
    exec python -m pytest -q --tb=line -p no:cacheprovider --disable-warnings "${failures[@]}"
fi
