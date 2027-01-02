# Run from parent of both lean worktrees with the locked environment active.
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
e=plans/rows/X138/evidence/costs
python "$e/prices.py"
python "$e/mutations.py"
python "$e/statements.py"
for option in '' options; do
    for d in tmle base; do
        PYTHONPATH="$PWD/$d/src:$PWD/$d" python "$e/parity.py" $option >"$d$option.out"
    done
    cmp "tmle$option.out" "base$option.out"
done
mapfile -t selected <"$e/selected.txt"
cd tmle
python -m tests.docs_impact --worktree --body-file ../plans/rows/X138/pr-costs.md
ruff check --exclude tests/canonical .
ruff format --check --exclude tests/canonical .
mypy
CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short tests/unit
python -m pytest -q --tb=short -k 'not test_the_warm_reading_finds_a_real_executor' "${selected[@]}"
