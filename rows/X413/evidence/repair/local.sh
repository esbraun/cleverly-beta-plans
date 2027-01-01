# Run from the parent of the three lean worktrees with the locked environment active.
set -eu
evidence=plans/rows/X413/evidence/repair
capture(){
    tree=$1
    shift
    (cd "$tree" && PYTHONPATH=$PWD/src:$PWD python ../tmle/tests/studies/cautions_replay.py "../$evidence/$tree.jsonl" --compact --random 12 "$@")
}
for tree in base before tmle; do capture "$tree"; done
for tree in base before; do capture tmle --against "../$evidence/$tree.jsonl"; done
