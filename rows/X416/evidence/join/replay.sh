# From the checkout. Pass before on JOIN and after on the edited tree.
set -eu
out=$(dirname "$0")
case "$1" in before|after) ;; *) exit 2 ;; esac
python "$out/compare.py" >"$out/$1.jsonl"
if [ "$1" = after ]; then
    cmp "$out/before.jsonl" "$out/after.jsonl"
    (cd "$out" && wc -l *.jsonl && sha256sum *.jsonl) >"$out/comparison.txt"
    status=0
    python "$out/mutate.py" >"$out/mutation.txt" 2>&1 || status=$?
    test "$status" = 1
    grep -q '^FAILED tests/unit/test_study_reading.py::test_withheld ' "$out/mutation.txt"
    grep -q '^FAILED tests/unit/test_learned_rule_optimal_regret_design.py::test_withheld_endpoints' "$out/mutation.txt"
fi
