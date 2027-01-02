"""Deterministic route checks. No study data."""
import warnings
import numpy as np
import pandas as pd
from cleverly.longitudinal import (LTMLE, SDR, IPSI, SequentialGComputation, SequentialIPW,
    ParametricGFormula as PG, DynamicRegimen)
from cleverly.interventions import Incremental, Shift
from cleverly.learners import GLM
from cleverly.estimators.serialize import dumps,loads
from cleverly.longitudinal.estimator import longitudinal_truncation_curve
from cleverly.validation import refute
from tests.unit.test_gformula_policy_tilt import panel
from tests.unit.test_unseen_history_share import HALF
from tests.unit.test_longitudinal_msm import DOSE

def attempt(name,fn):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            x=fn()
            print(name,"ok",getattr(x,"inference_status",type(x).__name__),
                  sorted(set(w.category.__name__ for w in ws)))
            return x
        except Exception as e:
            print(name,type(e).__name__,str(e).splitlines()[0][:230])
    return None

def check(x,model):
    y=loads(dumps(x))
    for k in x.estimates:
        assert x.psi(k)==y.psi(k)
    assert x.inference_status==y.inference_status
    assert str(x.summary())==str(y.summary())
    return y

data=panel()
data["id"]=np.arange(len(data))//3
data["wt"]=1+data.W*.2
roles=dict(outcome="Y",treatment=["A","B"],baseline=["W"],time_varying=[[],["L"]])
opts=dict(random_state=173,simultaneous=False)
g=np.column_stack([np.full(len(data),1/3),(1+data.L)/3])
tilt=Incremental(2.)
for first in (True,False):
    for kind,policy in [("half",HALF),("dose",Shift(0.,cap=None))]:
        rules=(tilt,policy) if first else (policy,tilt)
        plans={"q":DynamicRegimen("q",rules)}
        frame=data.copy()
        r=roles.copy()
        if kind=="dose":
            dose="B" if first else "A"
            frame[dose]=np.sin(np.arange(len(frame))*1.17)+frame[dose]
            r.update(continuous_treatment=[dose])
        print("tilt first",first,kind)
        model=PG(plans,**opts)
        attempt("plan",lambda:model._planned_fits(frame,**r))
        for name,extra in [("standard",{}),("cluster",dict(id="id")),("weight",dict(weights="wt")),
                           ("strata",dict(strata="W")),("missing",{}),("censor",dict(censoring=["C","D"])),
                           ("survival",dict(outcome=["Y1","Y"])),("repeats",{}),("bootstrap",{})]:
            d=frame.copy()
            kw={}
            if name=="missing":
                d.loc[d.index%11==0,"Y"]=np.nan
            if name in ("survival","censor"):
                left=d.index%11==0
                if name=="survival":
                    d["Y1"]=left.astype(int)
                    d.loc[left,"Y"]=1
                else:
                    d["C"]=(~left).astype(int)
                    d["D"]=1.
                    d.loc[left,["D","Y"]]=np.nan
                d.loc[left,["L","B"]]=np.nan
            if name=="repeats":kw["repeats"]=2
            if name=="bootstrap":kw["n_bootstrap"]=3
            x=attempt(name,lambda:PG(plans,**opts,**kw).fit(d,**(r|extra)))
            if x is None:continue
            fit=x.fits.get("q")
            if fit is not None:
                t=0 if first else 1
                p=x.mechanism.treatment_observed[t][:,1]
                q=2*p/(1+p)
                good=np.isfinite(p)
                np.testing.assert_allclose(fit.policy[t][good,1],q[good])
                if kind=="half":
                    np.testing.assert_allclose(fit.policy[1-t][d.B.notna(),1],.5)
                else:
                    raw=x.mechanism.policy_numerators["q"][2-t]
                    np.testing.assert_allclose(raw[d.B.notna()],1,atol=1e-8)
            attempt("save",lambda:check(x,model))
            if name!="standard":continue
            attempt("refit",lambda:model.refit(x.data))
            attempt("replay",lambda:longitudinal_truncation_curve(x,[.01]))
            attempt("refute",lambda:refute(x,tests=["subset"],estimand="ey_regimen[q]",n_replicates=3,random_state=173))
        attempt("contrast",lambda:PG({**plans,"other":DynamicRegimen("other",rules)},reference="q",**opts).fit(frame,**r))
        if kind=="dose":continue
        attempt("msm",lambda:PG(plans,msm=DOSE))
        for cls in (LTMLE,SDR,IPSI,SequentialGComputation,SequentialIPW):
            for known in (False,True):
                common=dict(outcome_learner=GLM(),treatment_learner=GLM())
                if cls is SequentialIPW:common.pop("outcome_learner")
                if cls in (LTMLE,SDR,IPSI):common.update(n_folds=1)
                attempt(cls.__name__+str(known),lambda:cls(plans,**common,**opts).fit(
                    frame,**r,treatment_probabilities=g if known else None))
        # Known history-dependent rule and a tilt have no stochastic policy numerator.
        rule=lambda h: np.asarray(h["W"])
        dynamic=(rule,tilt) if first else (tilt,rule)
        attempt("dynamic",lambda:PG({"d":DynamicRegimen("d",dynamic,rule_kind="known")},**opts).fit(frame,**r))
for first in (True,False):
    dose="B" if first else "A"
    d=data.copy()
    d[dose]=np.sin(np.arange(len(d))*1.17)+d[dose]
    d["C"]=1
    d["D"]=(d.index%13!=0).astype(int)
    d.loc[d.D==0,"Y"]=np.nan
    shift=Shift(.13,cap=None)
    mixed=(tilt,shift) if first else (shift,tilt)
    single=(HALF,shift) if first else (shift,HALF)
    p={k:DynamicRegimen(k,v) for k,v in [("mixed",mixed),("single",single)]}
    x=PG(p,reference="single",**opts).fit(d,**roles,continuous_treatment=[dose],censoring=["C","D"])
    t=2 if first else 1
    ratio=x.mechanism.policy_numerators["mixed"][t]
    assert np.any(abs(ratio-1)>.01)
    np.testing.assert_array_equal(ratio,x.mechanism.policy_numerators["single"][t])
    f=x.fits["mixed"]
    j=0 if first else 1
    a=d[["A","B"][j]].astype(int)
    q=f.policy[j][np.arange(len(d)),a]
    np.testing.assert_allclose(f.cumulative_numerator[:,1],q*ratio)
    print("shift",first,"ratio range",ratio.min(),ratio.max(),"contrast",list(x.estimates))
