# Reproduce the calibration and score failures on each parent.
for tree in part3 repair; do
    (
        cd "$W/$tree" || exit 1
        PYTHONPATH=$PWD/src:$PWD pytest -q --disable-warnings tests/unit/test_fold_average_record.py tests/unit/test_projection_deciding_outputs.py -k 'calibrated_residuals or test_an_unsolved_node_score_keeps_the_t_reference_of_each_estimate' >"$W/logs/$tree-fold" 2>&1
        tail -1 "$W/logs/$tree-fold"
    )
done
git sparse-checkout add '/tests/canonical/replicate_weight_tmle/pilot-rows.csv.gz' '/tests/canonical/replicate_weight_ltmle/pilot/pilot-rows.csv.gz'
pytest -q --disable-warnings tests/unit/test_replicate_weight{,_ltmle}_design.py -k 'a_declared_run_refuses_until_the_pilot_is_read or the_committed_pilot_recomputes or the_summary_reads_arms_with_withheld_refits' >"$W/logs/pilots" 2>&1
tail -1 "$W/logs/pilots"
pytest -q --disable-warnings tests/unit/test_projection_deciding_outputs.py >"$W/logs/projection2" 2>&1
tail -1 "$W/logs/projection2"
pytest -q --disable-warnings tests/unit/test_{adaptive_iptw_truncation,adaptive_iptw_composite,case_control,fold_average_record,stratified_targets,propensity_calibration}.py >"$W/logs/targeting2" 2>&1
tail -1 "$W/logs/targeting2"
pytest -q --disable-warnings tests/unit/test_{cautions,caution_counts,caution_sites,fold_training_floor,atmle_workflow,mediation_incremental,g14_width}.py >"$W/logs/touched2" 2>&1
tail -1 "$W/logs/touched2"
ruff check . >"$W/logs/lint2"
ruff format --check . >"$W/logs/format2"
mypy >"$W/logs/mypy2"
PYTHONHASHSEED=0 python "$E/compare.py" final >"$W/logs/final-compare"
tail -1 "$W/logs/final-compare"
