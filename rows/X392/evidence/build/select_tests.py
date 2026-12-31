"""Run in tmle. Match names, public routes, records, and reviewed call sites."""
from pathlib import Path
import re
out=Path(__file__).resolve().parent
match=re.compile(r"TargetContext|_retarget_detailed|_estimates_for|_fold_estimates|_stratum_estimates|_projection_memory|_Projection\b|effect_modification_coefficients|score_assessment|assess_score|ConditionalContrast|EffectModification|log_crr_projection|RERUNS_PENDING|few_cluster_point_estimands|\b(?:ratio_inverse|declared_ratio)\b|_ratio_jacobian|_ratio_probabilities|_declared_complete|\breviewed function|projection_log_ratio|_projection_prediction")
route=re.compile(r"\bTMLE\b|\.estimate\(|\.retarget\(|\.assess_score\(|\.workspace\(")
extra=re.compile(r"test_(?:ctmle|ctmle_logistic_plugin|ctmle_projection|ctmle_slim_path|(?:available|baseline|ctmle_search|point|structural|targeting_curve|riesz)_memory.*|memory_budget|projection_.*|replicate_projection_leverage|effect_modification.*|score_assessment.*|conditional_contrast|recorded_before|reruns_pending|documentation_api|documentation_links|docs_map|capabilities|study_provenance|planned_fits_parity|test_tiers|serialization)\.py$")
near=[]
broad=[]
for p in sorted(Path("tests").rglob("test_*.py")):
    if "canonical" in p.parts or p.name=="test_method_evidence.py":continue
    text=p.read_text(encoding="utf8")
    if match.search(text) or extra.fullmatch(p.name):
        near.append(p.as_posix())
    elif route.search(text):broad.append(p.as_posix())
print("candidates",len(broad)+len(near),"nearest",len(near))
for name,paths in [("selected",near),("indirect",broad)]:
    (out/(name+".txt")).write_text("\n".join(paths)+"\n",newline="\n")
