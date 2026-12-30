"""Select candidate tests by source names and fit routes. Run from the workspace."""
import ast,re,subprocess
from pathlib import Path
here=Path(__file__).parent
root=Path("tmle")
names=set()
touched=[]
for path in subprocess.check_output(["git","-C","tmle","diff","--name-only","fcae02df9","--","src"],text=True).splitlines():
    def definitions(tree):
        source=(Path(tree)/path).read_text() if (Path(tree)/path).exists() else ""
        return {node.name:ast.dump(node) for node in ast.walk(ast.parse(source)) if isinstance(node,(ast.ClassDef,ast.FunctionDef))}
    old,new=definitions("base"),definitions(root)
    changed=sorted(k for k in new if new[k]!=old.get(k))
    names.update(changed)
    touched.append(path+" "+" ".join(changed))
(here/"functions.txt").write_text("\n".join(touched)+"\n",newline="\n")
names.update("point_correction guard_in_force mechanism_index nearest_distance corrects_point declared_projection subtracted solved_corrections TargetContext ReducedSet ReductionFluctuation TMLE DRTMLE DRTMLEMethod AdaptiveIPTW CausalStudy EffectModification ConditionalContrast".split())
match=re.compile(r"\b("+"|".join(sorted(names))+r")\b")
direct=re.compile(r"\b(DRTMLE|DRTMLEMethod|ReducedSet|ReductionFluctuation|_uses_corrections|_solve_reduction|_solve_rows|_retarget_detailed|_fit_reduced|_estimates_for|effect_modification_coefficients|reduced_correction_parts|correction_parts|fit_reduced|_term_rows|_in_sample_learners|solved_corrections|_foldwise|solve_with_reduction|ReducedFit|reduced_crossfit)\b")
files=[]
near=[]
for p in sorted((root/"tests").rglob("test_*.py")):
    if p.name=="test_method_evidence.py": continue
    text=p.read_text(encoding="utf8")
    path=p.relative_to(root).as_posix()
    if direct.search(text) or re.search("riesz_(exact|memory_guard|targeting|parity)|drtmle|projection_(basis|deciding_outputs|fold_rank|methods_design)|point_memory|baseline_memory|memory_budget|targeting_curve_memory|planned_fits_parity|reviewed_functions|reduction_alternation|reduced_projection",p.name):
        near.append(path)
    if match.search(text) or path in near:files.append(path)
for group,paths in [("candidates",files),("nearest",near)]:
    print(group,len(paths))
    (here/(group+".txt")).write_text("\n".join(paths)+"\n",newline="\n")

keep=set("""riesz_targeting riesz_memory_guard riesz_exact riesz_parity baseline_memory_guard memory_budget point_memory_guard targeting_curve_memory planned_fits planned_fits_parity planned_fits_refit drtmle_projection drtmle_projection_once drtmle_reduced_routing drtmle_review_diagnostics drtmle_score_loads drtmle_crossfit drtmle_fit drtmle_missing drtmle_companion reduced_projection reduced_regressions reduced_submodel reduction_alternation influence_drtmle influence_gateaux_drtmle stratified_drtmle_exact support_key support_label support_rows support_review_fixes in_sample_donsker_gate projection_compositions projection_basis projection_deciding_outputs projection_fold_rank projection_methods_design replicate_projection_fits estimated_weight_status known_mechanism_weights learner_assessment score_check_units score_label cluster_centring_sites composite_missing_data few_cluster_point_estimands_design few_cluster_point_estimands_record arm_leverage bounded_mechanism documentation_settings refusal_codes post_fit_assessment_battery""".split())
selected=[f for f in near if Path(f).stem[5:] in keep]
assert len(selected)==len(keep)
(here/"selected.txt").write_text("\n".join(selected)+"\n",newline="\n")
print(len(selected),"selected")
