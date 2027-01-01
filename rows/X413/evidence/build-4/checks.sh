# W holds adjacent worktrees and logs. E is the absolute build-4 evidence directory.
# Restore the canonical directories named below in each applicable lean checkout.
# Run in the indicated worktree with the locked Python 3.13 environment.
export PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1
export JOBLIB_MULTIPROCESSING=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTEST_XDIST_AUTO_NUM_WORKERS=1
export PYTEST_ADDOPTS="-p no:cacheprovider --tb=short -k 'not test_level_pair_whole_family and not test_level_pair_reader'"
# JOIN, after adding the lmtp_shift, ctmle3_oat and multi_arm_ctmle3_oat canonical directories
pytest -q --disable-warnings tests/unit/test_{caution_sites,caution_counts,docs_map,test_tiers,fold_training_floor}.py
pytest -q --disable-warnings tests/unit/test_{replay_committed,ctmle_sequence_replay,shared_oat_replay,result_frames}.py
for f in cautions sweep_coverage refuter_draw_replay; do pytest -q --disable-warnings "tests/unit/test_$f.py"; done
pytest -q --disable-warnings tests/unit/test_capability_row_sweep.py -k 'not test_the_sweep_fails_on_exactly_the_named_kinds'
# Final worktree, with PART3 in the adjacent part3 worktree
PYTHONHASHSEED=0 python "$E/compare.py" final
python "$E/memory.py"
python "$E/mutations.py"
git sparse-checkout add '/tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz' '/tests/canonical/point_survival/property-replicates.parquet'
CLEVERLY_TEST_TIER=static pytest -q -n auto --dist loadgroup tests/unit
ruff check .
ruff format --check .
mypy
git sparse-checkout add '/tests/canonical/continuous_time_longitudinal/secondary-rows.csv.gz'
pytest -q --disable-warnings tests/unit/test_red_cell_ledger.py -k 'continuous-time-longitudinal'
bash "$E/routes.sh"
bash "$E/more.sh"
bash "$E/recheck.sh"
CLEVERLY_TEST_TIER=static pytest -q -n auto --dist loadgroup tests/unit
python "$E/callers.py"
