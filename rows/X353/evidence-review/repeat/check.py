from pathlib import Path
import runpy,inspect,pytest,warnings,traceback
import numpy as np
from tests.unit import test_boundary_node_mass as m,test_boundary_node_reach as b,test_thin_node_supplement_design as t
from cleverly.longitudinal import sequential as seq,estimator as est
from cleverly.inference import node_variance as nv
from cleverly.estimators.serialize import loads,dumps
from tests.studies import thin_node_supplement as s,thin_node_supplement_pilot as p
warnings.simplefilter("ignore")
r=m._path_policy()
names=[f"risk_regimen[plan @ t={i}]" for i in [2,1]]
for fit in [r,loads(dumps(r))]:
    print('read',fit.contrast(lambda x:x[0]-x[1],names).support.label,fit.ratio(*names).support.label,fit.to_frame().support.tolist(),'experimental' in str(fit.summary()))
for name in 'label one decision thin forty status gain law power size'.split():
    print('old',name)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(np.linalg,'norm',np.linalg.norm)
        mp.setattr(est,'_judge_unseen_means',est._judge_unseen_means)
        for attr in ['fit','logistic']:mp.setattr(s,attr,getattr(s,attr))
        try:runpy.run_path(str(Path(__file__).parents[1]/'build'/(name+'.py')))
        except Exception as e:print(type(e).__name__,str(e)[:120])
def change(mp,mod,attr,a,z):
    f=getattr(mod,attr)
    src=inspect.getsource(f)
    assert a in src,a
    local={}
    exec('from __future__ import annotations\n'+src.replace(a,z),vars(mod),local)
    mp.setattr(mod,attr,local[attr])
def check(mod,prefix,mutation):
    test,=[v for k,v in vars(mod).items() if k.startswith('test_'+prefix)]
    print(test.__name__,end=' ')
    for bad in [False,True]:
        with pytest.MonkeyPatch.context() as mp:
            if bad:mutation(mp)
            try:test(*([mp] if inspect.signature(test).parameters else []))
            except Exception as e:
                print(type(e).__name__,str(e)[:65],end=' ')
                if not bad:traceback.print_exc()
            else:print('pass',end=' ')
    print()
for prefix in ['a_trimmed_iterated','a_node_that_draws']:
    check(m,prefix,lambda mp:change(mp,seq,'_iterated_mass','return None, mass','return np.ones(weights.size), mass'))
check(m,'the_unseen_rule_reads',lambda mp:mp.setattr(nv,'analytic_decision_variance',lambda v,n:v-n.node_variance+n.decision_variance))
check(m,'a_row_whose_study',lambda mp:mp.setattr(est,'_boundary_node_labels',lambda x:x))
check(b,'a_node_without',lambda mp:change(mp,seq,'boundary_loadings','coefficient if cell.order is None else cell.order','np.ones(n)'))
check(b,'a_coefficient_whose',lambda mp:change(mp,seq,'boundary_loadings','largest = float(per_unit.max())','largest = 1.0'))
check(t,'a_report_that_skips',lambda mp:change(mp,s,'key_records','level.unseen_history is None','estimate.unseen is None'))
check(t,'the_oracle_arm',lambda mp:mp.setattr(s,'true_hazard',lambda *a:np.zeros(4)))
check(t,'the_gain_is',lambda mp:mp.setattr(s,'gain_p_value',lambda *a:.0))
check(t,'the_statuses_of',lambda mp:mp.setattr(s,'status_table',lambda x:__import__('pandas').DataFrame()))
check(t,'the_sizing_counts',lambda mp:change(mp,p,'pass_probability','n - lost','n','') if False else change(mp,p,'pass_probability','counted = flagged + lost','counted = flagged'))
