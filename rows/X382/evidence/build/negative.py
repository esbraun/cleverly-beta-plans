"""Separate IPW masks and restore all affected endpoint masks together in memory."""
from pathlib import Path
import inspect, importlib, sys, warnings
import pytest,numpy as np,cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/'src')
from tests.unit import test_positive_weight_nodes as t
warnings.simplefilter('ignore')
def swap(p,mod,name,mutate):
    m=importlib.import_module('cleverly.'+mod)
    orig=getattr(m,name)
    src=inspect.getsource(orig)
    changed=mutate(src)
    assert changed!=src
    ns={}
    exec('from __future__ import annotations\n'+changed,vars(m),ns)
    for k,v in list(sys.modules.items()):
        if (v is t or k.startswith('cleverly.')) and vars(v).get(name) is orig:
            p.setattr(v,name,ns[name])
def all_cause():
    d=t._sample()
    d['D1']=0.
    d['D2']=0.
    m=(d.A==1)&(d.Y1==0)&(d.wt>0)
    d.loc[m,'Y2']=(d.index[m]%2==0)*1.
    d.loc[m,'D2']=1.-d.Y2[m]
    r=t.SequentialIPW(t.ARMS,reference='b').fit(d,**dict(t.PANEL,outcome={'y':['Y1','Y2'],'d':['D1','D2']}))
    a=[f for f in r.fits.values() if f.horizon==2 and f.regimen.label=='a']
    assert len(a)==2 and all(2 in f.constant_terms for f in a)
def cause():
    t.test_deletion(t.SequentialIPW,'competing')
def reject(label,test):
    try:test()
    except (AssertionError,pytest.fail.Exception) as e: print(label,type(e).__name__,'caught',flush=True)
    else:raise AssertionError(label)
for term,test in [('data.event_by(time)',all_cause),('terms[time]',cause)]:
    test()
    with pytest.MonkeyPatch.context() as p:
        swap(p,'longitudinal.baselines','fit_ipw_cell',lambda s:s.replace(term+', followers)',term+', masks.following(time))'))
        reject(term,test)
    test()
def old(s):
    for w in ('weights','data.weights','obs_weights','fit.obs_weights'):
        s=s.replace(' & ('+w+' > 0.0)','')
    return s
cases={'exact SDR':lambda:t.test_exact_law(t.SDR,'a'),'exact LTMLE':lambda:t.test_exact_law(t.LTMLE,'b'),
       'default':lambda:t.test_target_and_initial_use_the_same_observations(False,False),
       'bounded':lambda:t.test_target_and_initial_use_the_same_observations(False,True),
       'ruled':lambda:t.test_target_and_initial_use_the_same_observations(True,False)}
with pytest.MonkeyPatch.context() as p:
    for mod,names in [('longitudinal.sequential','_fit_node_regression _fluctuate_node _fluctuate_node_bounded _fluctuate_node_ruled constant_nodes boundary_cells plan_recursion _untargeted_recursion_in_fold'),('longitudinal.sdr','_recursion'),('longitudinal.ipsi','_recursion'),('longitudinal.joint','_stitch_cell'),('longitudinal.baselines','fit_ipw_cell'),('riesz.longitudinal','_constant_node'),('validation.longitudinal','_longitudinal_nuisances')]:
        for name in names.split():swap(p,mod,name,old)
    for label,test in cases.items():reject(label,test)
for test in cases.values():test()
print('restored, all passed')
