"""Search direct names and public routes. Select nearest modules for the lean checkout."""

from pathlib import Path
import re
from tests.tiers import tier_of
import cleverly

assert Path(cleverly.__file__).resolve() == Path.cwd() / "src/cleverly/__init__.py"
print("tmle/src/cleverly/__init__.py")
here = Path(__file__).resolve().parent
direct = r"fit_reduced|orthonormal_terms|restore_terms|_TermTransform|estimators/reduced\.py|effect_modification\.py"
route = r"DRTMLE|ReducedSet|reduced_(outcome|mechanism|treatment|crossfit)|reduced_regression_plugin"
near = r"^(?:drtmle_(?:projection.*|fit|crossfit|review_diagnostics|reduced_routing|score_loads|companion|missing|missing_multi_arm|h1_symmetry)|.*_drtmle|reduced_.*|reduction_alternation|oracle_reductions|projection_.*|replicate_projection_fits|conditional_contrast|estimated_weight_status|known_treatment_mechanism|known_mechanism_weights|score_check_units|truncation_label|learner_assessment|learner_assessment_families|omitted_variable_.*|silent_outcome_routes|few_cluster_point_estimands_.*|cluster_jackknife|in_sample_donsker_gate|simulated_confounding|stopping_rule_engines|stratified_alternating|equation_summaries|keep_learners|refusal_codes|point_targeting_settings|point_contrast_support|assessment_cache_budget|planned_fits_refit|refusals_before_the_nuisance_fit|outcome_floor_routes|outcome_floor_fits|support_label|influence_gateaux_multi_collaborative|fold_policy_rules|refutation_gate)$"
extra = r"^(?:point_memory_guard|baseline_memory_guard|targeting_curve_memory|memory_budget|longitudinal_mixed_node_sites|recorded_before|docs_map|projection_deciding_units|projection_guard|documentation_api)$"
allfiles = []
selected = []
for p in sorted(Path("tests").rglob("test_*.py")):
    s = p.read_text(encoding="utf8")
    name = p.stem.removeprefix("test_")
    if not (
        re.search(direct + "|" + route, s, re.I)
        or re.match(extra, name)
        or re.search(r"reviewed.function", s, re.I)
    ):
        continue
    keep = (
        re.search(direct, s)
        or re.match(near, name)
        or re.match(extra, name)
        or re.search("reviewed.function", s, re.I)
    )
    tier = tier_of(p)
    run = bool(
        keep and tier != "static" and name not in {"method_evidence", "survival_drtmle"}
    )
    if run:
        selected.append(p.as_posix())
    allfiles.append(f"{tier} {'run' if run else '-'} {p.as_posix()}")
print(len(allfiles), "hits", len(selected), "selected beyond static")
for filename, rows in (("search.txt", allfiles), ("selected.txt", selected)):
    (here / filename).write_text("\n".join(rows) + "\n", newline="\n")
