"""Select nearby tests after checking both call sites and routes."""
import re
from pathlib import Path
tests=Path("tmle/tests/unit")
pattern=r"AdaptiveIPTW|median_estimates|median_covariance|_split_variance|_split_added|_critical_std_error|_input_reason|_difference_of_means|_takes_skew|_hidden|interval_reference|apply_leverage|_bootstrap_std_error|_assemble|_leveraged|_reach\(|_cuts\(|repeats\s*=|\.contrast\(|reviewed function|memory_guard|_split_base|policy_difference_interval|variance_multiplier\("
found=[x for x in tests.glob("test_*.py") if re.search(pattern,x.read_text(encoding="utf8"))]
print("hits",len(found))
near="""adaptive_iptw_api adaptive_iptw_composite adaptive_iptw_exact adaptive_iptw_fold_mechanism_cache adaptive_iptw_foldwise adaptive_iptw_pairing_design adaptive_iptw_refusals adaptive_iptw_refute adaptive_iptw_regimes adaptive_iptw_repeats adaptive_iptw_status adaptive_iptw_study_design adaptive_iptw_support adaptive_iptw_surface adaptive_iptw_truncation adaptive_iptw_untrainable arm_leverage arm_leverage_derived arm_leverage_compositions asymmetric_default band_scale boundary_node_variance bootstrap_intervals bootstrap_fast_path cluster_centring constant_arm_any_outcome correlated_contrast_interval derived_scale_and_bootstrap few_cluster_reference fold_average_record hidden_flag hidden_variance_refits inference interval_reference known_mechanism_weights learned_rule_contrast learned_rule_split_mean longitudinal_repeats missingness_tilt_targeted oat_repeated_stack observed_law_natural_course omitted_variable_repeats parameter_owners point_contrast_arithmetic policy_ratio_interval policy_ratio_interval_design policy_variance ratio_route repeated_crossfit replicate_weights results_cluster riesz_hidden_variance rule_widened_interval separable_contrast_variance skew_interval serialization point_memory_guard longitudinal_memory_guard longitudinal_memory_guard_drift longitudinal_memory_guard_pooled longitudinal_memory_guard_joint longitudinal_record_memory structural_memory_guard targeting_curve_memory memory_budget learned_rule_fold_covariance_sites longitudinal_mixed_node_sites small_sample_scale_sites package_metadata plotting_diagnostics refute_checkpoint recorded_before test_tiers documentation_api documentation_links summary_and_message_accuracy""".split()
chosen=[tests/("test_"+name+".py") for name in near]
assert all(x.exists() for x in chosen),[str(x) for x in chosen if not x.exists()]
print("nearest",len(chosen))
for f in sorted(chosen):
    print(f.relative_to("tmle").as_posix())
