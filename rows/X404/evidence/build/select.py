"""Run from the library root. Search test sources, excluding canonical data."""
import re
from pathlib import Path
from tests.tiers import tier_of
broad=re.compile(r'ParameterEstimate|make_estimate|linear_function|smooth_contrast|_mover_arms|_difference_arms|_difference_of_means|with_components|implied_correlation|interval_reference|hidden_variance|restricted_horizons|\.rmst\(|\.rmtl\(|LTMLE|RegimeContrast|RegimeMean|\.contrast\(|reviewed function|memory.guard')
near=re.compile(r'test_(restricted_mean_estimand|interval_reference|policy_ratio_interval|hidden_flag|hidden_variance_refits|correlated_contrast_interval|longitudinal_memory_guard.*|point_memory_guard|longitudinal_incidence_total|longitudinal_parameter_names|longitudinal_bound_refit_warning|small_sample_scale_sites|learned_rule_fold_covariance_sites|longitudinal_mixed_node_sites|inference|results_cluster|derived_scale_and_bootstrap|point_contrast_arithmetic|contrast_conveniences|documentation_api|test_tiers|documentation_links|asymmetric_default|policy_variance|longitudinal_repeats|ltmle_bootstrap|longitudinal_negative_controls|skew_interval|inference_status_registry|time_to_event_input|replicate_weights_longitudinal|clustered_cross_fitted_ltmle|boundary_node_variance|survival_guard_support|rule_widened_interval|event_free_node|cumulative_bound_omission_hazard|design_width_longitudinal|continuous_survival_functionals|asymmetric_audit|point_callback_kinds|point_contrast_support|log_ratio_inference|small_sample_scale)\.py')
for area in ('unit','e2e','diagnostics'):
    for p in sorted(Path('tests',area).rglob('test_*.py')):
        t=p.read_text()
        if tier_of(p)=='static': group='static'
        elif near.fullmatch(p.name): group='near'
        elif broad.search(t): group='deferred'
        else: continue
        print(group,p)
