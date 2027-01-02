"""Run in each import environment. No registered design or seed."""
import hashlib
import sys
import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
from cleverly._planned_fits import refit_plan
from tests.unit.test_planned_fits_refit import refit

def report(tag, result):
    for name,e in result.estimates.items():
        ic = hashlib.sha256(np.asarray(e.influence_curve).tobytes()).hexdigest()
        print(tag,name,float(e.psi).hex(),ic,e.support.label,result.inference_status)
    print(hashlib.sha256(result.to_frame().to_csv(index=False).encode()).hexdigest(),
          [str(w.message) for w in result.fit_warnings])

rng=np.random.default_rng(85035171)
n=320
w=rng.normal(size=n)
a=rng.binomial(1,.5,n)
y=(rng.normal(size=n)+.3*a+.2*w>0).astype(float)
frame=pd.DataFrame(dict(w=w,a=a,y=y,s=np.arange(n)%2,group=np.arange(n)//2,
                        wt=1+np.arange(n)%3,obs=(np.arange(n)%7!=0).astype(int)))
cases={"custom":({},{}),"default":({"cross_fit":False},{}),"mixed":({"cross_fit":False},{})}
if len(sys.argv)>1:
    from cleverly.learners import library
    from sklearn.linear_model import LinearRegression
    def quick(task, *, random_state=None):
        model = LogisticRegression() if task=="classification" else LinearRegression()
        return [("hist_gradient_boosting",model)]
    library.default_library=quick
    cases={"weights":({},{"weights":"wt"}),"strata":({},{"strata":["s"]}),
           "cluster":({},{"id":"group"}),"missing":({},{"delta":"obs"}),
           "repeats":({"repeats":2},{}),"bootstrap":({"n_bootstrap":2},{})}
for label,(settings,opts) in cases.items():
    print(label,flush=True)
    x=frame.copy()
    if "delta" in opts:
        x.loc[x.obs==0,"y"]=np.nan
    if label!="default":
        settings["treatment_learner"]=LogisticRegression()
    if label=="custom":
        settings.update(outcome_learner=LogisticRegression(),missingness_learner=LogisticRegression())
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        engine=TMLE(random_state=85035172,threads_per_fit=1,**settings)
        result=engine.fit(x,outcome="y",treatment="a",covariates=["w"]).single() if not opts else engine.fit(x,outcome="y",treatment="a",covariates=["w","s"] if "strata" in opts else ["w"],**opts).single()
        report("fit",result)
        saved=loads(dumps(result))
        report("saved",saved)
        print("refit count",refit_plan(result).total_fits)
        if label=="custom":
            replay=refit(result)
            report("replay",replay.single() if hasattr(replay,"single") else replay)
        est,_=engine.retarget(result.data,result.nuisance,estimands=tuple(dict.fromkeys(k.split("[")[0] for k in result.estimates)),
                              conditions=result.config.support_conditions)
        print("retarget",[(k,float(v.psi).hex(),v.support.label) for k,v in est.items()])
        print("warnings",[(w.category.__name__,str(w.message)) for w in caught])
