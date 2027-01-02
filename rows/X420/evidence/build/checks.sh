set -u
e=$1
log=$2
check() {
    name=$1
    shift
    date -u
    time "$@" >"$log/$name.log" 2>&1
    echo "$name $?"
    tail -1 "$log/$name.log"
}
check lint python -m ruff check --no-cache .
check format python -m ruff format --check --no-cache .
check types python -m mypy --cache-dir "$log/types"
args=(-m pytest -q --tb=line -p no:cacheprovider --disable-warnings)
check static env CLEVERLY_TEST_TIER=static python "${args[@]}" tests/unit
date -u
