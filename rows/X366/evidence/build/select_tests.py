"""Search the full test tree. Keep the closest modules when over 150."""
from pathlib import Path
import re
dest=Path(__file__).parent
hits={}
for p in sorted(Path('tests').rglob('test_*.py')):
    if p.name=='test_method_evidence.py':continue
    s=p.read_text(encoding='utf8')
    tags=[]
    if re.search(r'\b(_WeightlessFoldError|_Weightless|weightless_folds|_refuse_folds_without_a_value|_repeat_draws|_retarget_detailed|_submodel|_average_over_folds|_fold_estimates|folds_without_projection|_run_draws|derived_bootstrap|n_weightless|n_unidentified|withheld_reason|CVTargeting|BootstrapResult)\b',s):tags.append('direct')
    if re.search(r'\b(TMLE|CTMLE|DRTMLE|AdaptiveIPTW|TMLEMethod|CTMLEMethod|CrossFitting|CausalStudy|n_bootstrap|cv_evaluation|targeting_scheme|learned_rule|selection_split|selection_folds|retarget|run_bootstrap|run_index_bootstrap|contrast|fold_evaluated|tmle|bootstrap|n_failed)\b|\.estimate\(',s):tags.append('route')
    if re.search('memory',p.name):tags.append('memory')
    if re.search('unreviewed|\breviewed\b|allowlist|ALLOWED_(CALLS|FUNCTIONS)|function.*allow',s,re.I):tags.append('review')
    if tags:hits[p.as_posix()]=tags
def nearest(p,tags):
    n=Path(p).stem
    if 'direct' in tags:return True
    if 'memory' in tags and re.search('point|baseline|ctmle|budget|structural|guard_drift',n):return True
    if 'review' in tags:return True
    return bool(re.search(r'^test_(bootstrap|cv_|ctmle|fold_evaluated|projection_fold|planned_refits|learned_rule$|learned_rule_compositions|missing_outcome|fold_target|baseline_strata|cluster_bootstrap|point_bootstrap|bootstrap_|cv_target|learned_rule_(stacked|strata|bootstrap|crossfit|repeats)|weightless|retarget|split_plan|refusals_before|point_memory|tmle($|_)|crossfit|cross_fit|selection_split|repeated_crossfit|repeated_band|truncation_curve|planned_fit|serialization|documentation_api|documentation_links|study_provenance)',n))
files=[p for p,t in hits.items() if len(hits)<=150 or nearest(p,t)]
(dest/'search.txt').write_text(''.join(p+' '+' '.join(t)+'\n' for p,t in hits.items()),newline='\n')
(dest/'selected.txt').write_text(''.join(p+'\n' for p in files),newline='\n')
print(len(hits),'hits',len(files),'selected')
