# Run from the library root. The long list also includes generic TMLE parents.
rg -l 'ParametricMechanism|_oat_stack|logistic_newton|SuperLearner\(|CTMLE\(|TMLE\(' tests/unit tests/e2e -g 'test*.py' | sort >../broad
rg -il 'ParametricMechanism|ParametricFitDiagnostics|_oat_stack|oat_(multi_arm|parametric)_quadrature|FoldCoefficients|FoldStackProblem|logistic_newton|learners[./]parametric|_fit_per_arm_factors|_arm_state\(|ParametricOutcome|oat_design\s*=|strategy\s*=\s*["\x27]oat|stack_failure_plugin|ctmle-oat-per-arm-parametric|estimators\.ep\b' tests/unit tests/e2e -g 'test*.py' | sort >../routes
{
grep -Ev '(ctmle_logistic_plugin|shared_oat_replay|fold_policy_rules|study_design|declared_design|regimen_design|band_rerun|band_family_gates|point_ratio_evidence|study_seed_roots|red_cell_ledger|_sites|simulated_confounding|post_fit_assessment_battery|riesz_direct|natural_course_boundary|truncation_label|learned_rule_ep|verdict_setting_homes|selector_path_inference_reach)' ../routes
printf '%s\n' tests/unit/test_{point_memory_guard,ctmle_search_memory,ep_contract,planned_fits_parity,super_learner_refit_and_simplex,serialization}.py
} | sort -u >../selected
comm -23 ../broad ../selected >../indirect
comm -23 ../routes ../selected >../deferred
