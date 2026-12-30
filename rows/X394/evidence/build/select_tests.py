from pathlib import Path
import re

out = Path(__file__).parent
routes = r"LTMLE|SDR|IPSI|SequentialGComputation|SequentialIPW|ParametricGFormula|SurvivalDRTMLE|RieszLTMLE|SurvivalCTMLE|RegimeMean|RegimeContrast|LongitudinalTreatment|LongitudinalData|LongitudinalResult|ltmle|sdr|ipsi|IncrementalMean|IncrementalEffect|_SequentialEstimator|longitudinal_estimator|StructuralNestedMean|snmm|LongitudinalConfig"
fields = r"restricted_horizons|restricted_index|parameter_index|_longitudinal_parameter_keys|_preflight_policies|_preflight|_longitudinal_centring_warning|_risk_names|reported_targets|_row|structural_meaning|_longitudinal_generated_target|_survival_generated_target|_longitudinal_plasmode_target|_regimen_doses|_ipsi_deltas|_survival_risks|_plan_slots|_drawn_plan_slots|_contrast_sides|_over_time|_select|_regimen_roles|_check_grid_names|_check_parameter_names|_target_descriptors"
near = r"restricted_horizons|restricted_index|parameter_index|_longitudinal_parameter_keys|_preflight_policies|_longitudinal_centring_warning|_risk_names|reported_targets|structural_meaning|_longitudinal_generated_target|_survival_generated_target|_longitudinal_plasmode_target|_regimen_doses|_ipsi_deltas|_survival_risks|_plan_slots|_drawn_plan_slots|_contrast_sides|_target_descriptors|_check_report_names"
found = []
keep = []
for p in sorted(Path("tests").rglob("test_*.py")):
    if p.name == "test_method_evidence.py":
        continue
    s = p.read_text(encoding="utf8")
    hits = sorted(set(re.findall(r"\b(?:" + routes + "|" + fields + r")\b", s)))
    focus = re.search(r"\b(?:" + near + r")\b", s)
    area = re.search(
        r"longitudinal|ltmle|regimen|separable|hazard|survival|structural|plasmode|ipsi|sdr|mixed_node|fold_average|fitted_policy|tuned|learner|refute|restricted|replicate_weight|causal_study|summary|evalue|plotting_curves|bootstrap_fast|memory|_sites|reviewed",
        p.name,
    )
    if not (hits or area):
        continue
    found.append(f"{p.as_posix()} {' '.join(hits)}")
    if re.search(
        r"survival_ctmle(?:_planned_work)?[.]py|planned_fits_refit|planned_fits_parity|hazard_walk_blocks|longitudinal_generated_events|test_.*_sites|reviewed|test_.*memory|test_support_review_fixes",
        p.name,
    ):
        keep.append(p.as_posix())
        continue
    if re.search(
        r"continuous_|_design|_registry|_method_study|_harness|_committed|_gateaux_|_calibration|^test_(adaptive_iptw|categorical_ipsi|ipsi_(?!fit)|remainder|deep_ltmle|datasets|refuter_|few_cluster|learned_regimen|sdr_(?!e2e)|weight_calibration|sequential_baselines|ltmle_canonical|longitudinal_(classifier|markov|data|masks|projection|repeated|text|nuisance|at_risk|pooled|node_bounds|ratio_trim|msm_submodel)|pooled_longitudinal|repeated_outcome|point_)",
        p.name,
    ):
        continue
    if (
        focus
        or re.search(r"memory|_sites|reviewed", p.name)
        or (
            area
            and hits
            and re.search(
                r"restricted|longitudinal|ltmle|separable|plasmode|fitted_policy|mtp_tuned|ipsi|sdr|causal_study|structural_nested|refute|plotting_curves|evalue|bootstrap_fast|hazard_walk_blocks",
                p.name,
            )
        )
    ):
        keep.append(p.as_posix())
for stem, rows in (("candidates", found), ("selected", keep)):
    print(stem, len(rows))
    (out / (stem + ".txt")).write_text("\n".join(rows) + "\n", newline="\n")

from tests.tiers import tier_of

pending = [
    p
    for p in keep
    if tier_of(Path(p)) != "static"
    and Path(p).stem
    not in {
        "test_fitted_policy",
        "test_mtp_tuned_caps",
        "test_longitudinal_plasmode",
        "test_evalue_part_g",
        "test_replicate_weights_longitudinal",
        "test_longitudinal_parameter_names",
        "test_plotting_curves",
    }
]
print("pending", len(pending))
(out / "pending.txt").write_text("\n".join(pending) + "\n", newline="\n")
