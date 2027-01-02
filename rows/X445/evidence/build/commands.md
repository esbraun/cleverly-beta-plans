# Reproduction

Use the library worktree as the command root, the row's evidence/build directory
as E and evidence/plan/probes as PROBES. The comparison worktree uses its own
source and tests. One numerical thread per process. No registered draw.

```sh
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -c 'import cleverly; print(cleverly.__file__)'
python "$E/audit.py"
T=tests/unit/test_policy_ratio_interval.py
python -m pytest -q --tb=short "$T" -k 'missing_combined or missing_supplied_gradient_is_exact'
python -m pytest -q --tb=short "$T" -k 'missing or mar_node_credit'
python "$E/mutations.py"
PYTHONPATH="src:.:$PROBES" python "$E/unchanged.py"
PYTHONPATH="src:.:$PROBES" python "$E/matrix.py"
PYTHONPATH="src:.:$PROBES" python "$E/replays.py"
python -m pytest -q --tb=short "$T" -k 'gradient_split_note or gradient_saved'
python "$E/smoke.py"
python -m pytest -q --tb=short tests/unit/test_mar_linear_design.py
PR_BODY="$(cat "$E/body.md")" python "$E/docs.py"
for file in $(git diff --name-only -- docs); do python -m tests.prose --path "$file"; done
python "$E/offline_docs.py"
ruff check . --extend-exclude tests/canonical
ruff format --check . --extend-exclude tests/canonical
mypy
CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short $(cat "$E/static.txt")
python "$E/collection.py"
python -m pytest -q --tb=short --disable-warnings $(cat "$E/selected.txt") $(sed 's/^/--deselect=/' "$E/exclusions.txt")
```

For the red run use the step 1 tests against BASE source. Compare unchanged.py
outputs from the two worktrees with cmp. The route command was stopped at about
20 CPU-minutes. For continuation use the shard brief. Run only the failed static
node IDs on BASE. The archived result files and report give the final lines.
