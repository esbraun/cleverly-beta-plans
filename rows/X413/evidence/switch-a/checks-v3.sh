# Bash from tree root with E naming the evidence directory.
rununit() { python -m pytest -q --tb=short --disable-warnings "$@"; }
rununit tests/unit/test_{band_exports,support_surfaces,targeting_curves,estimated_weight_status}.py
rununit tests/unit/test_cautions.py -k 'in_print or eight_estimates or two_places or identity_and or score_limit'
rununit tests/unit/test_{estimated_weight_status,drtmle_fit,targeting_curves,cautions,rank_exposures_max_t}.py -k 'score_verdict_does_not or verdict_does_not_call or it_reproduces_the_ordinary or band_support_serialization or record_checks_are_distinct or bh_names_its_experimental_claim or the_summary'
rununit tests/unit/test_{summary_contract,cautions,rank_exposures_max_t}.py -k 'note_numbers_come or dose_note_uses or max_t_names_the_family'
rununit tests/unit/test_{cautions,cv_targeting,policy_ratio_interval,small_sample_scale}.py -k 'binary_custom_half or custom_target_records or average_over_folds or fold_average or centring'
rununit tests/unit/test_arm_leverage.py -k retarget
rununit $(cat $E/revised-tests.txt) --maxfail=10
rununit $(cat $E/revised-retry.txt) tests/unit/test_{missingness_tilt_targeted,sensitivity_limit_coverage_registry,learned_rule_ovb_limits_registry,learned_rule_bound_limits,continuous_survival_refute,binary_band_family}.py -k 'estimated_weights_with_a_known or mixed_reporting or experimental_note_names or continuous_qualification_changes or report_names_every_cause or estimate_cap_leaves or experimental_estimate_under_any or experimental_estimate_caps or t12_the_fitted or binary_band_family'
rununit tests/unit/test_binary_band_family.py tests/unit/test_cautions.py tests/unit/test_summary_contract.py -k 'binary_band_family or note_numbers_come or eight_estimates or in_print or two_places'
rununit tests/unit/test_cautions.py -k actual_fit_summaries
rununit tests/unit/test_cluster_status.py tests/unit/test_estimand_floors.py tests/unit/test_support_review_fixes.py tests/unit/test_longitudinal_cluster_status.py tests/unit/test_score_assessment_tmle.py -k 'a_bootstrap_summary_names_the_arm_mean_floor or a_bootstrap_that_reads_the_default_floor_fails or a_key_without_an_entry or the_readers_of_the_status or the_bootstrap_carries_the_label or a_guard_blind or a_threshold_of_zero_fails_the_witness or a_narrow_bound_makes_the_assessment_experimental or an_unmeasured_point_estimate_reads_the_default_floor or point_cluster_caution_on_each_report or the_bootstrap_carries_the_cluster_reading or the_guard_reads_effective_clusters or a_narrow_bound_marks_the_assessment'
bash "$E/final-checks.sh"
