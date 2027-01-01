"""Audit the raw split and try the fit's finalizer on that split."""
from check import *
import copy
from dataclasses import replace

def replay(r,i=0,**bounds):
    m=copy.copy(r.estimator)
    d=r.data
    n=r.repeats[i].nuisance
    names=r.config.estimands
    z=r.intermediate_value
    cond=r.config.support_conditions
    (a,f),w=capture(lambda:m.retarget(d,n,estimands=names,intermediate_value=z,conditions=cond,**bounds))
    if m._realized_splits(d)[1]>1:
        from cleverly.estimators.tmle import SplitPlan
        m.repeats=1
        if m.split_plan is not None:
            m.split_plan=SplitPlan.from_folds((n.folds,))
        m._frozen_folds,m._frozen_seeds=(n.folds,),None
    c=m._retarget_classification(d,n,tuple(names),conditions=cond,
        **{k:bounds.get(k) for k in ('g_bounds','g_bounds_conditional','nuisance_bound')})
    cfg=m._config(d,tuple(names),n.scaler,n.folds)
    cfg=replace(cfg,**{("missingness_bound" if k=="nuisance_bound" else k):v
        for k,v in bounds.items() if k!="missingness" and v is not None})
    if bounds.get("missingness") is not None:
        n=replace(n,missingness=bounds["missingness"])
    return a,w,m._leveraged(a,d,cfg,[n],c,z,[f],[a])

if __name__=='__main__':
    warnings.simplefilter('ignore')
    for cv in (False,True):
        r=one(1,cross_fit=cv)
        a,w,b=replay(r)
        print(cv,[v['ate'].ci for v in (r.estimates,a,b)])
