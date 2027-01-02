# Run from the directory containing the two worktrees, plans and the pinned battery.
# Use the locked development environment. The battery directory is a scratch copy
# with battery.diff applied. Run checks individually. No study draws.
E=plans/rows/X423/evidence/build
R=plans/rows/X423
B=7d97554d4cc1d2748c5d7be7a75b3e758620530b
A=test_estimator_invariances.py
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle"
bp() { PYTHONPATH="$PWD/base/src:$PWD/base" python "$@"; }
case "$1" in
  red) bp -m pytest -q red -k zero_mass --tb=short ;;
  battery) python -m pytest -q "battery/$A" --tb=short -rx ;;
  marks) python -m pytest -q "$A" -k 'drtmle-Z or direct_ate-Zdefault' --tb=short ;;
  basebattery) bp -m pytest -q "$A" -k 'drtmle-Z or direct_ate-Zdefault or dose_response-Z' --tb=short -rx ;;
  bits) bp "$E/bits.py" "$A" >base-bits.txt && python "$E/bits.py" "$A" >bits.txt && cmp base-bits.txt bits.txt ;;
  mutations|replay|assessment|stopping_inventory|test_selection) python "$E/$1.py" ;;
  pairs) python "$E/pairs.py" "battery/$A" ;;
  inventory) python "$R/probes/studies.py" ;;
  probes) bp "$R/independent-review/tmle_rule.py"; bp "$R/probes/check.py" "$A" ;;
  prose) files=$(git -C tmle diff --name-only "$B" -- docs); cd tmle || exit; for f in $files; do python -m tests.prose --path "$f"; done ;;
  docs) cd tmle && python -m tests.docs_impact --worktree --base "$B" --body-file ../body.md ;;
  quality) cd tmle || exit; mypy; ruff check --extend-exclude tests/canonical .; ruff format --check --extend-exclude tests/canonical . ;;
  static) cd tmle && CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit ;;
  first|last|related|quick|extra|bounds|two) mapfile -t files < <(awk -v group="$1" '$1 == group {print $2}' "$E/shards.txt"); cd tmle && python -m pytest -v --durations=10 "${files[@]}" ;;
  selected) shift; cd tmle && python -m pytest -v --durations=10 "$@" ;;
esac
