from read import *
def rng(rows,k):
 xs=[float(r[k]) for r in rows if r.get(k)]
 return ('%.5g'%min(xs)+'..%.5g'%max(xs)) if xs else '-'
for f in ['hazard_msm','hazard_mtp','hazard_multinode','hazard_time_varying_multinode','hazard_time_varying','eliminated_competing_events','separable_effects','survival_dr_tmle','survival_ctmle','known_sample_weights','learned_rule_intermediate','option_stopping_point','option_stopping_ltmle','option_treatment_adjustment','fold_evaluated_strata','mtp_boundaries','mtp_policy_variance','outcome_floor_targeting','sdr_repeated','replicate_weight_ltmle','drtmle_stratified','structural_nested_mean_study','full_refit_bootstrap','adaptive_iptw_pairing','survival_node_bounds']:
 print(f)
 for name in ['performance-tests','properties','equivalence']:
    groups=collections.defaultdict(list)
    for r in csv.DictReader((C/f/(name+'.csv')).open()):
        if name=='properties' and r['role']=='control' and f!='option_treatment_adjustment':continue
        groups[r.get('scenario') or r['property']+' '+r['cell']].append(r)
    for k,rs in groups.items():
        if name=='equivalence':
            print('paired',k,collections.Counter(r.get('passed') for r in rs))
        else: print(k,rs[0].get('replicates'),*(rng(rs,j) for j in ['coverage','se_ratio','standardized_bias']))
