# Start beside the two checkouts with the locked environment active.
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
R=plans/rows/X424
E=$R/evidence/build
P=$R/probes:$R/independent-plan-review:plans/rows/X399/independent-plan-review
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
python "$E/anchors.py"
python "$E/count.py"
python "$E/mutations.py"
python "$E/edges.py"
PYTHONPATH=$PYTHONPATH:$P python "$E/paths.py"
for name in compare repeat controls; do
    for tree in base tmle; do
        PYTHONPATH=$tree/src:$tree:$P python "$E/$name.py" > "$name-$tree.txt"
    done
    cmp "$name-base.txt" "$name-tmle.txt"
done
python -m tests.studies.x424 smoke
python "$E/conflicts.py"
cd tmle || exit 1
python "../$E/docs_check.py" --worktree --base HEAD --body-file "../$R/docs-waivers.md"
ruff check src scripts tests/unit tests/studies tests/tiers.py tests/docs_map.py docs
ruff format --check src scripts tests/unit tests/studies tests/tiers.py tests/docs_map.py docs
mypy
python -m pytest -q --disable-warnings --tb=short tests/unit/test_{policy_ratio_interval,hidden_variance_refits,hidden_flag}.py -k 'not whole_family and not level_pair_reader'
python -m pytest -q --disable-warnings --tb=short tests/unit/test_x424_design.py
CLEVERLY_TEST_TIER=static python -m pytest -q --disable-warnings --tb=short $(cat "../$E/static.txt")
python -m pytest -q --disable-warnings --tb=short $(cat "../$E/focus.txt") -k 'not tipping_value and not uncovered_fit_keeps and not combined_report_reads and not committed_verdicts'
python -m pytest -q --disable-warnings --tb=short $(cat "../$E/last.txt")
