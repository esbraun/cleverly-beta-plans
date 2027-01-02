# From the parent of the checkouts with the locked environment on PATH.
# Run independently. Run the red case on the pristine worktree.
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTEST_ADDOPTS='-p no:cacheprovider --tb=short'
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle"
row=plans/rows/X422
ev=$row/evidence/build
pin=d03e08fc926fbccc60215741d5f009a46d741ba5
(cd base && PYTHONPATH=src:. python -m pytest -q --runxfail 'tests/unit/test_estimator_invariances.py::test_invariance[iptw-Y]')
PYTHONPATH=base/src:base python "$row/probes/public.py"
bash "$ev/mutations.sh"
bash "$ev/replay.sh"
(
    cd tmle
    python -m tests.prose --path docs/technical-reference/adaptive-iptw.md
    python -m tests.prose --path docs/development/releases.md
    python -m tests.docs_impact --worktree --base "$pin"
    python "../$ev/site.py" ../html
    python "../$ev/pages.py" ../html
    python "../$ev/check-render.py" ../html
    bash "../$ev/gates.sh"
    bash "../$ev/core.sh"
    bash "../$ev/design.sh"
    python "../$ev/search.py"
    python "../$ev/partial.py"
    bash "../$ev/docs.sh"
    python "../$ev/related.py"
    python "../$ev/remainder.py"
)
