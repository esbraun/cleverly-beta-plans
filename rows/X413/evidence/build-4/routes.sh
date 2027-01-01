# Each line is a separate single-worker selection. The driver logs the last result.
group() {
    label=$1; shift
    pytest -q --disable-warnings "$@" > "$W/logs/$label" 2>&1
    echo "$label $(tail -1 "$W/logs/$label")"
}
group touched tests/unit/test_{cautions,caution_counts,caution_sites,fold_training_floor,atmle_workflow,mediation_incremental,g14_width}.py
group weights tests/unit/test_{arm_leverage,arm_leverage_derived,clustered_leverage,few_cluster_reference,support_reason_text}.py
group levels tests/unit/test_constant_level.py
group scores tests/unit/test_{longitudinal_cluster_status,outcome_floor_witnesses,projection_deciding_outputs,projection_fold_rank}.py
group designs tests/unit/test_{replicate_weight_design,replicate_weight_ltmle_design,point_measured_targets}.py
group rebuilt tests/unit/test_{two_phase,two_phase_weight_label,hidden_variance_refits,continuous_survival_bootstrap}.py
