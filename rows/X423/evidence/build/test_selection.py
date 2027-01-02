"""Find routes, reviewed source checks and guard tests. List the narrower test run."""
from pathlib import Path
import re
from tests.tiers import tier_of
area=r"TMLE\b|TMLEMethod|DirectRiesz|RieszTMLE|drtmle|riesz_tmle|method=[\"']tmle|_stop_context|solve_bounded_mechanism|solve_armwise_bounded_mechanism|solve_with_reduction|plan_dictionaries|rule_thresholds|_moment_trains|check_direction|joint_rule_ratio|_stage_dictionaries|StopContext|_solve_missing_observation_mechanism|solve_projection_once|fit_regimens_msm|rule_contributions|_negligible_bar|direct_diagnostics|plan_regimen_dictionaries|_classify\(|_run_hazard\(|solve_fluctuation|_rule_state|_solve_fluctuation|_solve_reduced_mechanism|_projection_tilt|_solve_missing_treatment_mechanism|_solve_missing_outcome_reduction|_fit_stage\(|fit_point\(|_point_memory_prediction|_plan_extras|_nuisances\(|_stage_fits\(|_climbing\(|_streamed_balance|_bind_dictionaries|_riesz_memory_check|history_kinds|\bclipping\(|\btails\("
near=r"test_(?:stopping_rule.*|reduction_alternation|drtmle_missing|drtmle_fit|drtmle_projection_once|drtmle_companion|hazard_targeting_rules|riesz_(?:targeting|exact|parity|support|direct|longitudinal|persistence|assessment|mar|refusals|memory_guard|streamed)|(?:point|longitudinal|survival_ctmle)_memory_guard.*|best_iterate|step_bound|fluctuation_score|influence_drtmle|adaptive_iptw_exact|adaptive_iptw_foldwise|adaptive_iptw_truncation|drtmle_projection_coding|bounded_mechanism|mechanism_fluctuation|fluctuation|replicate_weights_longitudinal|projection_basis_longitudinal|longitudinal_node_bounds|drtmle_flexible|drtmle_crossfit)\.py"
for p in sorted(Path("tmle/tests/unit").glob("test_*.py")):
    s=p.read_text()
    if re.search(near,p.name) or re.search(area,s) or re.search("reviewed functions|reviewed set|reviewed sites",s):
        tier=tier_of(p)
        print("static" if tier=="static" else "run" if re.fullmatch(near,p.name) else "cut",p.name)
