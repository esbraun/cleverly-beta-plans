# Each line is a separate single-worker selection. The driver logs the last result.
group() {
    label=$1; shift
    pytest -q --disable-warnings "$@" > "$W/logs/$label" 2>&1
    echo "$label $(tail -1 "$W/logs/$label")"
}
group targeting tests/unit/test_{adaptive_iptw_truncation,adaptive_iptw_composite,case_control,fold_average_record,stratified_targets,propensity_calibration}.py
group covariance tests/unit/test_{cluster_jackknife,cluster_jackknife_fitted,replicate_weights,replicate_weights_longitudinal}.py
group repeated tests/unit/test_{oat_repeated_stack,outcome_adaptive_per_arm_extensions,repeated_crossfit,rule_widened_interval}.py
group trial tests/unit/test_{planned_fits_parity,planned_fits_refit}.py -k 'trial or atmle or a_replay_patches or the_replay_patches'
group retention tests/unit/test_{point_policy_mtp,longitudinal_mtp_censored,hazard_mtp,no_censoring_node,thin_data}.py
