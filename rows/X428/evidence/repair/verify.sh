set -eu
F=plans/rows/X428/evidence/repair
E=plans/rows/X428/evidence/join
case "$1" in
static)
  bash "$E/checks.sh" static >repair-static.log 2>&1 || bash "$E/failures.sh" repair-static.log >repair-base.log 2>&1
  ;;
all)
  (cd tmle; ruff check --extend-exclude tests/canonical .; ruff format --check --extend-exclude tests/canonical .; mypy) >repair-tools.log 2>&1
  for n in x428_mutations mutations more_mutations; do
    python "$F/$n.py" >"$F/$n.txt"
  done
  bash "$E/checks.sh" required >repair-required.log 2>&1
  ;;
esac
