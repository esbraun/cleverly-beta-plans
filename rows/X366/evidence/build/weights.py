from pathlib import Path
from importlib import import_module
import re
import numpy as np
files = sorted(p for p in Path('tests/studies').rglob('*.py') if re.search('cv_evaluation|targeting_scheme|learned_rule|CTMLE', p.read_text(encoding='utf8')))
print(len(files), "modules")
print("n_bootstrap", [p.name for p in files if 'n_bootstrap' in p.read_text(encoding='utf8')])
def mod(name):
    return import_module('tests.studies.'+name)
def check(name, frame, col="w"):
    w=np.asarray(frame[col])
    print(name,len(w),w.min())
    assert w.min()>0
for name in ['_fold_evaluated_strata_law','_learned_rule_strata_law','_learned_rule_stacked_law','_learned_rule_compositions_law','_learned_rule_optimal_compositions_law']:
    m=mod(name)
    for s in ([s for s,c in m.LAWS.items() if c.weighted] if 'strata' in name else ['weighted']):
        for size in ([1000,2000] if 'strata' in name else [2000]): check(name+' '+s,m.draw(s,size,0))
for name in ['_learned_rule_optimal_regret_law','_learned_rule_fold_covariance_law']:
    m=mod(name)
    check(name,m.draw(m.CELLS['weights'],0))
m=mod('_design_width_law')
check('weighted_2k',m.draw(m.DESIGNS['weighted_2k'],0),'weight')
m=mod('clustered_arm_reference')
for k,c in m.CELLS.items():
    frame=m.draw(c,m.sample_rng(k,0,0))
    if 'weight' in frame: check('clustered_arm_reference '+k,frame,'weight')
m=mod('clustered_unequal_cvtmle')
for n in (60,m.PRIMARY_N): check(m.CLUSTER_AVERAGE+' nominal '+str(n),m.draw_scenario(m.CLUSTER_AVERAGE,n,0)[0].assign(w=lambda f:1/f["size"]))
for s in ['binary_active_weighted','three_arm_active_weighted']:
    for size in (1500,2000): check('parametric '+s,mod('canonical_ctmle_oat_per_arm_parametric_extensions').sample(s,size,0),'wt')
for law in [mod('oat_per_arm_laws').BINARY_WEIGHTED,mod('oat_per_arm_extension_laws').STRATA_MISSING_WEIGHTED]:
    for size in (2000,2250 if 'strata' in law.name else 1500): check(law.name,law.sample(size,0)[0],'wt')
m=mod('missingness_tilt_inference')
for s,c in m.SCENARIOS.items():
    if c.weighted: check(s,m.draw_scenario(s,1000,0)[0],'wt')
m=mod('_inverse_weight_laws')
check('LW',m.draw('LW',2000,0,0),m.WEIGHT)
m=mod('support_cases')
for opts in [{},{'y':'continuous'},{'delta':True},{'n':1500},{'arms':3},{'clusters':200,'n':1200,'weights':'cluster_average'}]:
    check('support '+str(opts),m.frame(**({'weights':True}|opts)))
