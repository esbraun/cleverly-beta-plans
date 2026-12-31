"""Run in tmle. Inspect the full test tree and retain the nearest routes."""

from pathlib import Path
import re
from tests.tiers import tier_of

folder = Path(__file__).resolve().parent
direct = re.compile(
    r"\b(?:incidence_total|_fit_draw|_refit_bound|_with_incidence|_incidence|_incidence_path|_incidence_loadings|_covered_terminal|smooth_contrast|transform_estimate|_unspecified_contrast|linear_functional|_restricted_estimates|_with_restricted|_msm_estimates|median_derived|_Reported|_draw_estimates)\b"
)
through = re.compile(
    r"\b(?:ParameterEstimate|LongitudinalResult|LongitudinalRepeat|LTMLE|SDR|IPSI|SequentialIPW|SequentialGComputation|ParametricGFormula|RegimeContrast|LongitudinalTreatment|LongPanel|TimeToEvent|MSMRegimenFit|_SequentialEstimator|RegimenFit|_estimates|_linear|_restricted|_replay_truncation|make_estimate|_delta_gradient|_inference_status|supplies_inference|constant_node_plugin|sparse_arm_plugin|_cache_token|__getstate__)\b|\.(?:contrast|rmst|rmtl)\("
)
near = set(
    """longitudinal_memory_guard longitudinal_memory_guard_drift longitudinal_memory_guard_joint longitudinal_memory_guard_pooled baseline_memory_guard blip_memory_guard continuous_longitudinal_memory memory_budget point_memory_guard structural_memory_guard survival_memory targeting_curve_memory planned_fits_longitudinal planned_fits planned_fits_refit planned_fits_parity planned_refits post_fit_assessment_battery refusal_codes refute_sampled longitudinal_mixed_node_sites bootstrap_fast_path ltmle_bootstrap serialization hazard_walk_blocks arm_leverage_derived boundary_node_variance inference_status_reach inference_status_registry contrasts contrast_conveniences bootstrap_intervals bootstrap_resolved_estimands bootstrap_percentile_support results_cluster_bootstrap narrowed_bootstrap_band restricted_mean_estimand unseen_history_status isotonic_projection isotonic_binding_witness hazard_full_cells hazard_empty_cells hazard_msm replicate_weights_longitudinal replicate_projection_leverage influence_gateaux_longitudinal_policy pooled_longitudinal_targeting sequential_baselines sdr_construction longitudinal_incidence_total longitudinal_repeats documentation_api docs_map hazard_survival ltmle_msm cross_fitted_longitudinal_msm hazard_clever_views hazard_limit_targets hazard_pooled hazard_time_varying influence_gateaux_longitudinal influence_gateaux_longitudinal_msm longitudinal_masks longitudinal_projection_pieces longitudinal_projection_units longitudinal_msm longitudinal_policy_msm longitudinal_refutation longitudinal_summary longitudinal_support_frame longitudinal_terminal_preflight longitudinal_score_label projection_basis_longitudinal working_model_constant_cells working_model_few_events_design keep_learners_longitudinal known_mechanism_weights_longitudinal learner_assessment_longitudinal eliminated_competing_law ltmle_competing_method_study weighted_estimand_longitudinal continuous_survival_memory riesz_memory_guard""".split()
)
groups = {"static": [], "near": [], "other": []}
for p in sorted(Path("tests").rglob("test_*.py")):
    if p.stem == "test_method_evidence":
        continue
    text = p.read_text(encoding="utf8")
    reviewed = re.search(
        r"reviewed.functions?|reviewed.sites?|REVIEWED_FUNCTIONS|reviewed.callers?",
        text,
        re.I,
    )
    specific = (
        "memory" in p.stem or direct.search(text) or p.stem[5:] in near or reviewed
    )
    if not (specific or through.search(text)):
        continue
    tier = "static" if tier_of(p) == "static" else "near" if specific else "other"
    groups[tier].append(p.as_posix())
for key, files in groups.items():
    print(key, len(files))
    (folder / (key + ".txt")).write_text("\n".join(files) + "\n", newline="\n")
