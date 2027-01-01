"""Produce the file lists from the library checkout."""
from pathlib import Path
import re
from tests.tiers import tier_of
root=Path("tests/unit")
files=sorted(root.glob("test_*.py"))
def paths(stems):
    selected=[root/("test_"+stem+".py") for stem in stems.split()]
    assert all(p.exists() for p in selected),[p for p in selected if not p.exists()]
    return selected
core=paths("projection_basis best_iterate projection_basis_longitudinal step_bound stopping_rule_engines")
guards=paths("point_memory_guard longitudinal_memory_guard longitudinal_memory_guard_drift longitudinal_memory_guard_joint longitudinal_memory_guard_pooled")
close=paths("""fluctuation fluctuation_score targeting_failures stopping_rule stopping_rule_longitudinal
continuous_msm_weighted_fluctuation cross_fitted_longitudinal_msm longitudinal_msm_submodel
longitudinal_projection_pieces drtmle_projection_coding drtmle_projection_once hazard_targeting_rules
longitudinal_score_label pooled_longitudinal_targeting longitudinal_bound_refit_warning
projection_guard projection_fold_rank score_check_units remainder_msm ctmle_projection
reduction_alternation riesz_targeting hazard_step_slope""")
more=paths("""msm msm_submodel longitudinal_msm continuous_msm drtmle_projection
projection_compositions longitudinal_truncation_refit bootstrap_fast_path
longitudinal_repeats longitudinal_node_bounds longitudinal_verdict_scope
msm_projection_weights projection_deciding_units projection_deciding_outputs
stopping_rule_report rule_widened_interval option_support refusal_codes
targeting_curve_memory documentation_api""")
close=[p for p in close if p.stem.removeprefix("test_") in "fluctuation fluctuation_score targeting_failures stopping_rule continuous_msm_weighted_fluctuation longitudinal_msm_submodel drtmle_projection_coding longitudinal_score_label score_check_units".split()]
search=r'_solve_fluctuation_bounded|solve_fluctuation|BestIterate|iterate=.best|step_bound|free_basis|TMLE\(|TMLEMethod\(|LTMLE\(|msm=|effect_modification=|reviewed.function|fluctuation[./]iterative'
candidates=[p for p in files if re.search(search,p.read_text())]
static=[p for p in files if tier_of(p)=="static"]
out=Path(__file__).parent
for name,group in dict(core=core,guards=guards,close=close,more=more,static=static,candidates=candidates).items():
    print(name,len(group))
    (out/(name+".list")).write_text("".join(str(p)+"\n" for p in group))
omitted=sorted(set(candidates)-set(static+core+guards+close))
(out/"omitted.list").write_text("".join(str(p)+"\n" for p in omitted))
print("omitted",len(omitted))
