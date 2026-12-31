#!/usr/bin/env bash
# The one final run of X408, or its rehearsal. Brief: final-run.md.
#   final-run.sh check <work dir>   checkouts, environment and every launch check. Draws nothing.
#   final-run.sh dev <work dir>     the short rehearsal on development seeds.
#   final-run.sh final <work dir>   the final test. ONCE.
set -euo pipefail
mode=$1; W=$2
PLANS_CLONE=$(cd "$(dirname "$0")/../.." && pwd)
TMLE_CLONE=${TMLE_CLONE:-/home/user/cleverly-tmle}
export HARNESS_COMMIT=e999d218d273a95c2802d717a06a7cde85a74e47
export TABLE_COMMIT=3992d44c4d10f80d4c2c4c945da856478d4489aa
export BUILD_COMMIT=041d48960a974c4531986168558d133f4d01c550
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH PYTHONOPTIMIZE OPENBLAS_CORETYPE
E=plans/rows/X408/evidence/harness
if [ "$mode" = check ]; then
  mkdir "$W"; cd "$W"; mkdir scratch
  git -C "$PLANS_CLONE" worktree add -q --detach "$W/plans" HEAD
  for pair in base:$TABLE_COMMIT tmle:$BUILD_COMMIT; do
    t=${pair%%:*}
    git -C "$TMLE_CLONE" cat-file -e "${pair#*:}^{commit}"
    git -C "$TMLE_CLONE" worktree add -q --no-checkout --detach "$W/$t" "${pair#*:}"
    git -C "$t" sparse-checkout set --no-cone 'src/*' '/*.toml' '/README.md'
    git -C "$t" checkout -q
  done
  uv venv -q -p 3.13 env
  VIRTUAL_ENV=$W/env uv pip install -q --no-deps -r "$E/dependencies.txt"
fi
cd "$W"
(cd "$E" && "$W/env/bin/python" -c "import schedule; print('launch checks passed', schedule.review())")
case $mode in
  check) ;;
  dev) env/bin/python "$E/run.py" dev scratch/rehearsal ;;
  final) env/bin/python "$E/run.py" final scratch/single ;;
  *) exit 2 ;;
esac
