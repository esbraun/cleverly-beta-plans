"""Check comparison scope and the changed readings against named source rows, without drawing samples."""
from read import *
def table(study,name='properties'):
 return list(csv.DictReader((C/study/(name+'.csv')).open()))
def check(study,cell,**fields):
 rows=[r for r in table(study) if r['cell']==cell]
 assert len(rows)==1,(study,cell)
 for k,v in fields.items():
    assert round(float(rows[0][k]),len(v.partition('.')[2]))==float(v),(cell,k,v,rows[0][k])
 print(study,cell,fields)
for s,n in [('adaptive_iptw',0),('adaptive_iptw_pairing',94),('eliminated_competing_events',8),('survival_node_bounds',12),('replicate_weight_ltmle',0),('structural_nested_mean_study',21),('sdr_repeated',26)]:
 rows=table(s,'equivalence')
 assert len(rows)==n and all(r['passed']=='True' for r in rows)
 print(s,n,collections.Counter(r['scenario'] for r in rows))
for s,key in [('drtmle_stratified','ate[V=2]'),('tmle3_stratified_msm','msm[W][V=2]')]:
 for r in table(s,'equivalence'):
    if r['estimand']==key: print(s,key,*(k+'='+r[k] for k in ('calibration_excess_upper','calibration_excess_resolution','paired_ci_lower','paired_ci_upper','mean_margin','passed')))
check('npcausal_stratified_incremental','logit_v2_a__correctly_specified',se_ratio_ci_lower='0.7982',se_ratio_ci_upper='0.9931',coverage_ci_lower='0.9372',coverage_ci_upper='0.9626')
check('default_bands','cde_z0__simultaneous_band',coverage_ci_lower='0.9119',coverage_ci_upper='0.9397')
check('default_bands','categorical_ltmle__simultaneous_band',coverage_ci_lower='0.9191',coverage_ci_upper='0.9458')
check('fold_evaluated_strata','binary_sparse_ey1_s0__diagnostic',coverage='0.9685',stacked_coverage='0.9165',se_ratio='0.9858',stacked_se_ratio='0.9837')
for cell,cov in [('binary_sv_one_step__witness','0.8534'),('binary_ss_one_step__witness','0.3020'),('continuous_sv_one_step__witness','0.9988'),('continuous_ss_one_step__witness','0.7504'),('ln_ey1__plain','0.8407'),('ln_ey1__widened','0.9782')]:
 check('option_stopping_point',cell,coverage=cov)
check('full_refit_bootstrap','boot_ey_crossfit__correctly_specified',se_ratio_ci_lower='1.1663',se_ratio_ci_upper='1.3066')
check('full_refit_bootstrap','boot_ate_crossfit__correctly_specified',se_ratio_ci_lower='1.2019',se_ratio_ci_upper='1.3336')
check('mtp_boundaries','p4_sdr__correctly_specified',coverage='0.9347',se_ratio='0.9412')
for s in ['long_horizon_categorical_ltmle','mtp_policy_variance','mtp_pricing','separable_effects','survival_ctmle','snmm_clustered_thin','drtmle_foldwise']:
 for name in ['performance-tests','properties']+({'survival_ctmle':['reported-cells'],'snmm_clustered_thin':['references']}.get(s,[])):
    for r in table(s,name):
        key=r.get('cell') or r.get('scenario')
        if not re.search('third_arm|respond_vs_ref__k5__learned|p5.*twin|atom_|pricing.*tau[35]|s2_or10_qwrong|^mid$|^ate__foldwise|^ate__pooled|^cross_fitted$|^in_sample$',key):continue
        if r.get('role')=='control' and not key.startswith('third_arm'):continue
        print(s,key,*(k+'='+r[k] for k in ('implementation','estimand','n','role','replicates','coverage','se_ratio','standardized_bias','median_count') if k in r))
print('PASS')
check('mtp_policy_variance','p4_sdr__wald',coverage='0.939',se_ratio='0.952',se_ratio_ci_lower='0.924',se_ratio_ci_upper='0.983')
check('mtp_policy_variance','p4_sdr_twin__correctly_specified',coverage='0.954',se_ratio='1.016')
check('mtp_policy_variance','p4_sdr__superlearner__wald',coverage='0.940',se_ratio='0.959')
print('Verified the three distinct Wald cells')
