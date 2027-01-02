# Run in the library checkout. Use a scratch directory for output.
rg -l 'TMLE\(|TMLEMethod\(|\.estimate\(|_preflight_fit_configuration|_check_arm_weights|_repeat_draws|_retarget_detailed|preflight_discrete_policies|_design_methods|AdaptiveIPTW\(|_bootstrap_point_estimates|_refute_fit|_check_policies|_preflight_selection_folds|_resolve_pair|_check_arm_cache|_WeightlessFoldError|_refuse_arm_without_respondent|REVIEWED|reviewed functions' tests/unit -g 'test_*.py' | sort >"$1/alltests"
rg -l 'reviewed functions|reviewed.*(function|method)|REVIEWED_FUNCTION|_repeat_draws|_preflight_fit_configuration|_retarget_detailed' tests/unit -g 'test*.py' |sort >"$1/reviewed"
{
echo tests/unit/test_point_arm_weight.py
echo tests/unit/test_weightless_fold.py
grep -E 'test_(point_memory_guard|riesz_memory_guard|arm_without_respondent|refit_configuration_preflight|refusals_before_the_nuisance_fit|regimes|replicate_weights|bootstrap_fast_path|point_policy_mtp|adaptive_iptw_truncation|weighted_cluster_preflight|refute_sampled|training_support_counts|adaptive_iptw_regimes)\.py' "$1/alltests"
cat "$1/reviewed"
} | awk '!a[$0]++' >"$1/nearest"
grep -vxFf "$1/nearest" "$1/alltests" >"$1/outside-focus.txt"
