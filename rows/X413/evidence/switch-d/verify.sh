# From the parent of the checkouts with the locked environment active.
set -u
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export RUFF_NUM_THREADS=2
e=plans/rows/X413/evidence/switch-d
run_check() {
    name=$1
    shift
    (time "$@") >"$name.log" 2>&1
    printf '%s exit %s\n' "$name" "$?"
}
run_check readers bash "$e/readers.sh"
run_check sphinx bash "$e/build.sh"
run_check links python "$e/links.py"
run_check format bash -c 'cd tmle && ruff format --check $(git diff --name-only)'
run_check ruff bash -c 'cd tmle && ruff check src scripts tests/unit'
run_check mypy bash -c 'cd tmle && mypy'
run_check prose bash -c 'cd tmle; for f in $(git diff --name-only); do python -m tests.prose --path "$f"; done'
