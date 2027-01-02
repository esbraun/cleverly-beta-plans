import warnings
import numpy as np
import pandas as pd
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
from cleverly.interventions import Rule, Static
from cleverly.learners._sklearn_logistic import logistic_regression
from cleverly.inference.results import linear_functional
from tests.unit.test_level_bound import spaced
from cleverly.longitudinal.estimator import _refit_bound

names=["ey_regime[r]", "ey_regime[always 0]"]
def check(tag, stage, result, estimates):
    def pair(w):
        return linear_functional(estimates,dict(zip(names,[w,-w])),n=result.n,
             cluster=result.data.cluster,name="gain",scale="difference")
    for sign in (1,-1):
        one=pair(sign)
        for d in (.5,1e-90,1e-150):
            p=pair(sign*d)
            print(tag,stage,sign,d,p.inference,p.support.label,p._restored,flush=True)
            if tag!="plain":
                assert p.supplies_inference == one.supplies_inference
            if p._restored:
                assert one._restored
                np.testing.assert_allclose(np.asarray(p.ci)/d,one.ci,rtol=2e-12,atol=1e-14)

def run(tag):
    i=np.arange(1200)
    w,a=i%2,i//2%2
    y=((i//4*37+w*7+a*5)%101<30+10*w+20*a).astype(float)
    if tag!="plain":
        y[(a==1)&(w==1)]=0
    frame=pd.DataFrame(dict(W=w,A=a,V=i//4%7,Y=y,wt=1+i%3,cl=i//8))
    opts={"weights":"wt"}
    if tag=="zero":
        frame.loc[0,"wt"]=0
    if tag=="reverse":
        frame=frame.iloc[::-1].reset_index(drop=True)
    if tag=="cluster":
        opts["id"]="cl"
    if tag=="missing":
        frame["Delta"]=(i%13!=0).astype(int)
        frame.loc[i%13==0,"Y"]=np.nan
        opts["delta"]="Delta"
    if tag=="strata":
        frame["S"]=i//8%2
        opts["strata"]="S"
    est=TMLE(interventions=[Static(0),Rule(lambda h:h["W"],"r",rule_kind="known")],
             estimands=["ey_regime","ate_regime"] if tag=="strata" else ["ey_regime"],
             reference="always 0" if tag=="strata" else None,
             cross_fit=tag in ("folds","repeat"),n_folds=5,
             repeats=3 if tag=="repeat" else 1,n_bootstrap=8,
             outcome_learner=logistic_regression(),treatment_learner=logistic_regression(),
             missingness_learner=logistic_regression() if tag=="missing" else None,
             simultaneous=False,random_state=6137)
    r=est.fit(frame,outcome="Y",treatment="A",covariates=["W","V"]+(["S"] if tag=="strata" else []),**opts).single()
    check(tag,"fit",r,r.estimates)
    saved=loads(dumps(r))
    check(tag,"reload",saved,saved.estimates)
    print(tag,"failed draws",r.bootstrap.n_failed,flush=True)
    for j,draw in enumerate(saved.repeats):
        es,_=saved.estimator.retarget(saved.data,draw.nuisance,estimands=["ey_regime"])
        check(tag,"retarget"+str(j),r,es)

with warnings.catch_warnings(record=True) as messages:
    warnings.simplefilter("always")
    unit,at=spaced.__wrapped__()
    for d in (1e-90,1e-150):
        r=loads(dumps(at(d,8)))
        replay=_refit_bound(r,r.repeats[0],(.01,1.))
        for kind in ["rmst","rmtl"]:
            key=kind+"_regimen[mix vs fixed @ t=2]"
            p=r[key]
            print("boot",kind,d,p._restored,p.bootstrap.ci,flush=True)
            np.testing.assert_allclose(np.asarray(p.bootstrap.ci)/d,unit[key].bootstrap.ci,rtol=2e-12,atol=1e-14)
            assert p._restored
        assert replay.estimates
    for tag in ["plain","level","zero","reverse","cluster","folds","repeat","strata","missing"]:
        messages.clear()
        run(tag)
        print(tag,"warnings",sorted(set(w.category.__name__ for w in messages)))
