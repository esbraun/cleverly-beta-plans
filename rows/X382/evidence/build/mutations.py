"""Mutate one function in memory, verify a negative control and restore it."""
import inspect, warnings, importlib, sys
from pathlib import Path
import pytest, cleverly
from tests.unit import test_positive_weight_nodes as t
from cleverly.longitudinal import sequential as seq
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/'src')
warnings.simplefilter('ignore')
failures=[]
def check(mod,name,old,new,test,*args):
    m=importlib.import_module('cleverly.'+mod)
    fn=getattr(m,name)
    src=inspect.getsource(fn)
    assert old in src,old
    out={}
    exec('from __future__ import annotations\n'+src.replace(old,new),vars(m),out)
    with pytest.MonkeyPatch.context() as p:
        for k,v in list(sys.modules.items()):
            if (v is t or k.startswith('cleverly.')) and vars(v).get(name) is fn:
                p.setattr(v,name,out[name])
        def run():
            with pytest.MonkeyPatch.context() as patch:
                test(*(args or ([patch] if 'monkeypatch' in inspect.signature(test).parameters else [])))
        try: run()
        except (Exception,pytest.fail.Exception) as e:
            print(name,old,'->',new,test.__name__,type(e).__name__,str(e)[:75],flush=True)
        else:
            failures.append((name,old))
    assert getattr(m,name) is fn
    run()
s='longitudinal.sequential'
for suffix,ruled,bounded in [('',False,False),('_ruled',True,False),('_bounded',False,True)]:
    for old,new in [(', rows)',', fitted_on)'),('[rows] == constant','[fitted_on] == constant'),('obs_weights >','loss_weights >')]:
        check(s,'_fluctuate_node'+suffix,old,new,t.test_target_and_initial_use_the_same_observations,ruled,bounded)
for f,test,args,weight in [
    ('_fit_node_regression',t.test_per_arm_and_planned_fits,[],'data.weights'),
    ('constant_nodes',t.test_exact_law,[t.SDR,'b'],'fit.obs_weights'),
    ('boundary_cells',t.test_saved_consumers,[t.LTMLE],'fit.obs_weights'),
    ('plan_recursion',t.test_per_arm_and_planned_fits,[],'weights'),
    ('_untargeted_recursion_in_fold',t.test_folds_and_saved_steps,[t.LTMLE],'data.weights')]:
    check(s,f,f' & ({weight} > 0.0)','',test,*args)
for mod,f,test,args,w in [
    ('longitudinal.sdr','_recursion',t.test_folds_and_saved_steps,[t.SDR],'data.weights'),
    ('longitudinal.ipsi','_recursion',t.test_incremental_training_and_repeated_outcome,[],'data.weights'),
    ('longitudinal.joint','_stitch_cell',t.test_joint_candidates,[],'data.weights'),
    ('riesz.longitudinal','_constant_node',t.test_riesz_cross_fit,[],'obs_weights'),
    ('validation.longitudinal','_longitudinal_nuisances',t.test_saved_consumers,[t.SDR],'fit.obs_weights')]:
    check(mod,f,f' & ({w} > 0.0)','',test,*args)
for a,test,args in [('time',t.test_deletion,[t.SequentialIPW,'competing']),('horizon',t.test_ht_end_of_study,[])]:
    old=f'masks.following({a})'
    check('longitudinal.baselines','fit_ipw_cell',old+' & (weights > 0.0)',old,test,*args)
check('longitudinal.msm','fit_regimens_msm','prepared[k].fitted_on)','prepared[k].fitted_on & (data.weights > 0))',t.test_pooled_refusal_reads_all_followers,t.LTMLE,1)
print('survived',failures)
assert not failures
