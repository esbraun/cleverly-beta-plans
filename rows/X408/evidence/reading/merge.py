import pickle
"""Numerical comparisons with and without signed leaves, including real X334 inputs."""
from rows import w
from unittest.mock import patch
from tests.unit.test_longitudinal_incidence_total import panel,fit,names,total,L,rule
from cleverly.inference.results import transform_estimate
from cleverly.inference.delta import Transform
from cleverly.inference.multiplier import simultaneous_bands
from cleverly.estimators.serialize import dumps, loads
from cleverly.exceptions import CapabilityError
from dataclasses import replace
from copy import copy,deepcopy
import numpy as np
np.random.seed(88002)
original=w.E._with_incidence
def watched(data,report,models):
    before=w.digest(w.freeze(report.estimates))
    result=original(data,report,models)
    assert before==w.digest(w.freeze(report.estimates))==w.digest(w.freeze(result.estimates))
    assert not any(w.leaves(report.estimates).values())
    return result

def numeric(a,b):
    for field in ('psi','variance','plugin_std_error','acceleration','small_sample_df','reference_df','deciding_df','design_df','effective_df','_added','_hidden'):
        assert w.freeze(getattr(a,field))==w.freeze(getattr(b,field)),field
    assert w.array(a.influence_curve)==w.array(b.influence_curve)
def withheld(e):
    assert e.inference=='constant_node_plugin' and not e.supplies_inference
    assert not e._flag and 'p_value' not in e.to_dict()
    assert np.isfinite(e.plugin_std_error)
    for op in (lambda:e.std_error,lambda:e.ci,lambda:e.pvalue,lambda:e.wald_test(),
               lambda:simultaneous_bands([e],random_state=408003,n_replicates=99)):
        try:op()
        except CapabilityError as exc:assert 'constant' in str(exc).lower(),str(exc)
        else: raise AssertionError('reopened')
def variants(r):
    k=names()
    return [total(r),r.contrast(np.sum,k),r.contrast(np.sum,k,scale='ratio'),
            r.contrast(np.sum,k,transform=Transform.log()),
            r.contrast(lambda x:np.log(x.sum()),k),
            transform_estimate(total(r),Transform.log()),
            r.contrast(np.sum,names('rule vs ctl')+names('ctl'))]
for hazard in (False,True):
    with patch.object(w.E,'_with_incidence',watched):
        r=fit(panel(40),hazard=hazard)
    off=w.stripped(r)
    old=variants(off)
    for view in (r,deepcopy(r),loads(dumps(r))):
        for a,b in zip(variants(view),old,strict=True):
            assert b.supplies_inference and a._incidence
            numeric(a,b)
            withheld(a)
        for k in (names('rule vs ctl'),names('rule',1)):
            a=view.contrast(np.sum,k)
            assert a.supplies_inference
            assert w.snapshot(a)==w.snapshot(off.contrast(np.sum,k))
        ratio=lambda x:x[:2].sum()/x[2:].sum()
        e=view.contrast(ratio,names()+names('ctl'),scale='ratio')
        assert w.snapshot(e)==w.snapshot(off.contrast(ratio,names()+names('ctl'),scale='ratio'))
    e=total(r)
    for a in [copy(e),replace(e),deepcopy(e),pickle.loads(pickle.dumps(e))]:
        assert a._incidence==e._incidence
        numeric(a,e)
        withheld(a)
    print('hazard',hazard,'total',e.psi,e.plugin_std_error,'ratio to control',view.contrast(ratio,names()+names('ctl'),scale='ratio').inference)
for multiple in [False,True]:
    d=panel(40)
    d.loc[d.W==1,['P2','Q2']]=[1,0]
    d.loc[d.W==1,['P1','Q1']]=[0,0]
    opts={}
    if multiple:
        d['B']=np.where(d.P1+d.Q1,np.nan,np.random.default_rng(408010).integers(2,size=len(d)))
        opts=dict(plans=dict(rule=L.DynamicRegimen('rule',(rule,rule),rule_kind='known'),ctl=[0,0]),treatment=['A','B'],time_varying=[[],[]])
    with patch.object(w.E,'_with_incidence',watched):
        r=fit(d,**opts)
    off=w.stripped(r)
    for view in (r,deepcopy(r),loads(dumps(r))):
        k=names('rule vs ctl')
        s=view[k[0]]
        assert s._added>0 and s._incidence and bool(s._flag)==multiple
        assert w.freeze(s)==w.freeze(off[k[0]]) and s.to_dict()==off[k[0]].to_dict()
        tr=Transform('double',lambda x:2*x,lambda y:y/2,lambda x:2)
        mapped=transform_estimate(s,tr)
        assert mapped._incidence==s._incidence and mapped._inherited_flag in mapped.support.reason and mapped._inherited_flag
        assert w.snapshot(mapped)==w.snapshot(transform_estimate(off[k[0]],tr))
        for key in (k,k+names('ctl')):
            e=view.contrast(np.sum,key)
            b=off.contrast(np.sum,key)
            assert b.supplies_inference and e._inherited_flag==b._inherited_flag and e._inherited_flag
            assert e._inherited_flag not in e.support.reason
            numeric(e,b)
            withheld(e)
            for a in (copy(e),replace(e),pickle.loads(pickle.dumps(e))):
                assert e._inherited_flag==a._inherited_flag and e._incidence==a._incidence
                withheld(a)
            direct=view.contrast(np.sum,key,transform=tr)
            post=transform_estimate(e,tr)
            withheld(direct)
            withheld(post)
            assert direct._incidence==post._incidence and direct.support==post.support
            numeric(direct,post)
            assert direct.to_dict()==post.to_dict()
            assert bool(direct._inherited_flag) and bool(post._inherited_flag)!=multiple
    print('decisions',1+multiple,'source hidden',s._added,'derived',e.inference,'inherited',bool(e._inherited_flag),'direct vs post',bool(direct._inherited_flag),bool(post._inherited_flag))
