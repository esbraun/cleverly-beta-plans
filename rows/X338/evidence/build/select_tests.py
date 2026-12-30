"""Find direct names, shared inference builders, routed fits and reviewed functions."""

from pathlib import Path
import re

root = Path("tests")
ev = Path(__file__).parent
all_files = []
selected = []
for p in sorted(root.rglob("test_*.py")):
    if p.stem == "test_method_evidence":
        continue
    s = p.read_text(encoding="utf8")
    direct = re.search(
        r"omission_error|omitted_ratio|_msm_estimates|_truncation_status|_truncation_mode|_node_status|_read_node|_fit_node|_derived_omission|omission_reach|_fitted_replay_matches|prefix_omission|_finish_inner|_coefficient_status|_projection_omission|residual_size|clipped_mass|truncated_cumulative_plugin|_refit_bound|_NodePieces|_SlotValues|_LongitudinalReplayRecipe|_warn_parameter_statuses",
        s,
    )
    shared = re.search(
        r"make_estimate|ParameterEstimate|LongitudinalResult|BlipProjection|MSMRegimenFit|median_estimates|_decided|smooth_contrast|transform_estimate|_refit_template|_estimates|_fit_draw|LTMLE|SDR|RegimenFit|bound_ratio|omitted_curve|first_order_curve|omission_centring|MSM\(",
        s,
    )
    reviewed = re.search("reviewed functions|REVIEWED_FUNCTIONS|REVIEWED|reviewed call", s)
    memory = "memory" in p.name and re.search(
        "longitudinal|blip|hazard|structural|survival|msm|budget", p.name
    )
    routes = "BlipProjection" in s or (
        re.search("LTMLE|SDR|longitudinal|hazard", s)
        and re.search(r"msm\s*=|MSM\(|msm_fit|[\x22\x27]msm[\x22\x27]", s)
    )
    near = re.search(
        "blip|longitudinal_msm|longitudinal_bounds|coefficient_bound|msm_cumulative_bound|working_model_few_events|hazard_msm|hazard_walk_blocks|longitudinal_truncation|cumulative_bound|inference_results|influence_estimate|derived_omission",
        p.name,
    )
    if direct or shared or reviewed or memory or routes or near:
        all_files.append(p.as_posix())
        if direct or reviewed or memory or routes or near:
            selected.append(p.as_posix())
for name, files in (("matches", all_files), ("selected", selected)):
    (ev / (name + ".txt")).write_text("\n".join(files) + "\n", newline="\n")
    print(name, len(files))

narrow = [
    s
    for s in selected
    if re.search(
        "blip|msm|coefficient|cumulative_bound|longitudinal_(memory|projection|cluster|repeats|truncation|bounds|policy|ratio_trim|refutation)|working_model|unseen_history|truncation_label|hazard_walk|projection_(deciding|thin|guard)|replicate_projection|estimand_floors|cluster_centring|documentation_runtime|planned_fits_refit|inference_status_registry|survival_memory|structural_memory|continuous_longitudinal_memory|serialization|band_exports|bootstrap_intervals|constant_arm|ipsi_e2e|sdr_e2e|summary_and_message|plotting_result_matrix|simulated_confounding",
        s,
    )
]
(ev / "nearest.txt").write_text("\n".join(narrow) + "\n", newline="\n")
print("nearest", len(narrow))
