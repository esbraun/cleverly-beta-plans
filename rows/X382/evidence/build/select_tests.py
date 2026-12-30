"""Search test sources for affected calls, route builders and reviewed sites."""
from pathlib import Path
import re
out=Path(__file__).resolve().parent
near=r'\b(?:_fit_node_regression|_fluctuate_node(?:_ruled|_bounded)?|constant_nodes|constant_target|boundary_cells|plan_recursion|_untargeted_recursion_in_fold|fit_regimen|_pooled_targeting|_fold_fluctuations|fit_regimens_msm|fit_ipw_cell|_stitch_cell|_longitudinal_nuisances|_constant_node|_target_node|_recursion|_targeted)\b'
route=r'\b(?:LTMLE|SDR|IPSI|SequentialGComputation|SequentialIPW|RieszLTMLE|LongitudinalTreatment|RegimeMean|RegimeContrast|SurvivalCTMLE|LongitudinalData|prepare_node|untargeted_recursion|FrequencyReplicate|_SequentialEstimator|RegimenFit|fit_regimen_riesz|fit_cells_ipsi|fit_cells_sdr)\b'
topic=r'ipsi_fit|ipsi_exact_laws|sdr_exact_laws|sdr_bounds_and_clipping|sdr_e2e|longitudinal_generated_events|positive_weight_nodes|boundary_node_variance|constant_arm_any_outcome|no_censoring_node|joint_seam|joint_stack|bootstrap_fast_path|ltmle_bootstrap|replicate_weights_longitudinal|riesz_longitudinal|longitudinal_(?:node_bounds|fold_assignments|policy_plumbing|baselines|ipsi|sdr|nuisance|truncation|memory|repeated|targeting|stack)|cross_fitted_longitudinal|stopping_rule_longitudinal|mtp_tuned_caps|pooled_longitudinal|sequential_baseline|incremental_longitudinal|keep_learners_longitudinal|planned_fits_longitudinal|hazard_walk_blocks|best_iterate|step_bound|longitudinal_msm|^test_(?:ipsi|sdr|ltmle|longitudinal|longitudinal_policy|longitudinal_validation|longitudinal_joint)\.py'
all_tests=[];selected=[]
for p in sorted(Path('tests').rglob('test_*.py')):
    if p.name=='test_method_evidence.py': continue
    s=p.read_text(encoding='utf8')
    reasons=[]
    if re.search(near,s): reasons.append('direct')
    if re.search(route,s): reasons.append('route')
    if re.search('reviewed (functions|sites|calls)|REVIEWED_|_REVIEWED|reviewed set',s,re.I) or p.name.endswith('_sites.py'): reasons.append('review')
    if 'memory' in p.name and re.search('longitudinal|survival|baseline|riesz|ltmle',p.name): reasons.append('memory')
    if re.search(topic,p.name): reasons.append('topic')
    if reasons==['direct'] and not re.search('longitudinal|ipsi|sequential|ltmle',s,re.I): reasons=[]
    if not reasons: continue
    all_tests.append(p.as_posix()+' '+' '.join(reasons))
    if set(reasons)-{'route'}:selected.append(p.as_posix())
print('matches',len(all_tests),'nearest',len(selected))
for name,ls in [('matches',all_tests),('selected',selected)]:
    (out/(name+'.txt')).write_text('\n'.join(ls)+'\n',newline='\n')
