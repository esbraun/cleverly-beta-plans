# Run at the common parent. Per-study files and complete TSV blocks resume in place.
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$pwd/tmle/src;$pwd/tmle"
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$c='plans/rows/X345/evidence/count'
$py='env/Scripts/python.exe'
$point='adaptive_iptw adaptive_iptw_pairing adaptive_iptw_regime_missing_crossfit adaptive_iptw_repeats adaptive_tmle_selective adaptive_tmle_trial learned_rule_intermediate mediation_incremental mediation_incremental_slow_g mediation_static omitted_variable_bound_plugin tmle_cde score_assessment score_assessment_compositions'.Split(' ')
$more='known_score_att replicate_weight_tmle tmle3_stratified_msm tmle3 repeated_crossfit tmle3_msm default_bands band_t_reference outcome_floor_targeting ep_outcome_types working_model_few_events small_sample_wald asymmetric_wald'.Split(' ')
$missing='ovb_limit_coverage conditional_projection learned_rule_fold_covariance learned_rule_optimal_regret learned_rule_optimal_compositions projection_evidence learned_rule_ovb_limits fold_evaluated_strata learned_rule_strata tmle_learned_weighted tmle_mar_arm_indexed_cvtmle tmle_mar_attributable tmle_mar_natural_course tmle3_cvtmle cvtmle_fold zepid_cvtmle omitted_variable_bound marginal_bound_limit_coverage option_stopping_point ovb_limit_default_level ovb_limit_plain learner_assessment_point learner_assessment_reassignment learner_assessment_families inverse_weight_calibration_families refuter_calibration_point refuter_sampled'.Split(' ')
$long='ltmle_repeated ipsi_repeated sdr_repeated longitudinal_repeated_crossfit sequential_baselines_study parametric_gformula_study refuter_calibration_longitudinal categorical_incremental in_sample_design_width_longitudinal learner_assessment_longitudinal inverse_weight_calibration_longitudinal cumulative_bound_omission npcausal_longitudinal_incremental longitudinal_incremental_dropout mtp_tuning mtp_tuning_extensions mtp_pricing'.Split(' ')
$keys=Get-ChildItem $c -Filter '*.G.json' | ForEach-Object { $_.Name.Split('.')[0] }
$verify=Get-ChildItem "$c/verify" -Filter '*.json' | Where-Object { $_.Name.Split('.').Length -eq 5 } | ForEach-Object { $_.BaseName }
& $py "$c/inventory.py" register
& $py "$c/inventory.py" @keys
& $py "$c/freeze.py"
& $py "$c/questions.py"
& $py "$c/verify.py" @verify
& $py "$c/historical.py"
& $py "$c/point.py" @point
& $py "$c/more.py" @more
& $py "$c/split.py"
& $py "$c/cuts.py"
& $py "$c/long.py" fast @long
& $py "$c/learner.py"
& $py "$c/thin.py" primary
& $py -c "import sys;sys.path.insert(0,'$c');import thin as t;[t.count(t.thin,'G',k,60000) for k in ('rows_msm','packed_msm')]"
& $py "$c/missing.py" @missing
& $py "$c/expect.py"
& $py "$c/laws.py"
& $py "$c/public.py"
& $py "$c/tables.py"
