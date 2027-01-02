from dataclasses import replace
import warnings
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier, DummyRegressor
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.longitudinal.estimator import _refit_bound
from cleverly.estimators.serialize import loads,dumps
from cleverly.inference.results import linear_functional

def run(tag):
    i=np.arange(480)
    a,b,s,z=i%2,i//2%2,i//4%2,i//8
    event=(z%7<1+a+s)&~((a==1)&(s==1))
    frame=pd.DataFrame(dict(A=a,B=np.where(event,np.nan,b),S=s,E=event.astype(int),
        Y=(event|(z%11==2)).astype(float),wt=1+i%3,cl=i//4))
    opts={}
    if tag=="weighted":
        frame.loc[0,"wt"]=0
        opts["weights"]="wt"
    if tag=="cluster":
        opts["id"]="cl"
    if tag=="missing":
        frame["C1"]=1
        frame["C2"]=np.where(event,np.nan,(i%13!=0).astype(float))
        frame.loc[frame.C2==0,"Y"]=np.nan
        opts["censoring"]=["C1","C2"]
    mix=DynamicRegimen("mix",(lambda h:np.asarray(h["S"]),1),rule_kind="known")
    def engine(d):
        return LTMLE({"mix":mix,"fixed":(0,1)},reference="fixed",
            n_folds=5 if tag in ("folds","repeats") else 1,repeats=3 if tag=="repeats" else 1,
            random_state=6137,treatment_learner=DummyClassifier(),outcome_learner=DummyClassifier(),
            censoring_learner=DummyClassifier(),pseudo_learner=DummyRegressor(),simultaneous=False,
            restricted_horizons=(2*d,),n_bootstrap=0 if tag=="repeats" else 8)
    unit=engine(1).fit(frame,treatment=["A","B"],baseline=["S"],outcome=["E","Y"],**opts)
    d=1e-150
    r=engine(d).fit(replace(unit.data,time_grid=(d,2*d)))
    saved=loads(dumps(r))
    for result in (r,saved):
        for kind in ("rmst","rmtl"):
            key=kind+"_regimen[mix vs fixed @ t=2]"
            p=result[key]
            print(tag,kind,p.inference,p.support.label,p._restored,p.bootstrap is not None,flush=True)
            assert p.supplies_inference==unit[key].supplies_inference
            if p.supplies_inference:
                np.testing.assert_allclose(np.array(p.ci)/d,unit[key].ci,rtol=2e-12,atol=1e-14)
    for draw in saved._repeats:
        replay=_refit_bound(saved,draw,(.01,1.))
        names=["risk_regimen[mix @ t=1]","risk_regimen[fixed @ t=1]"]
        def _gain(es,keys,w):
            return linear_functional(es,dict(zip(keys,[w,-w])),n=saved.n,cluster=saved.data.cluster,name="gain",scale="difference",support_kind="restricted_mean_difference",own_target=True)
        for sign in (1,-1):
            p=_gain(replay.estimates,names,sign*d)
            q=_gain(replay.estimates,names,sign)
            print(tag,"replay",sign,p.inference,p.support.label,flush=True)
            assert p.supplies_inference==q.supplies_inference
            if p.supplies_inference:
                np.testing.assert_allclose(np.array(p.ci)/d,q.ci,rtol=2e-12,atol=1e-14)

for tag in ("weighted","cluster","missing","folds","repeats"):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            run(tag)
        except ValueError as exc:
            print(tag,type(exc).__name__,str(exc)[:240],flush=True)
        print(tag,sorted(set(w.category.__name__ for w in ws)),flush=True)
