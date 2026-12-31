"""Run from workspace with tmle/src and tmle on PYTHONPATH."""
import warnings
from unittest.mock import patch
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE, LongitudinalData

def case(seed, hazard=False, bound=True, p=None, **options):
    rng = np.random.default_rng(seed)
    i = np.arange(240 if hazard else 96)
    a = i % 2
    w = rng.normal(size=i.size)
    y = rng.binomial(1, np.where(a, p or (.10 if hazard else .08), .32))
    df = pd.DataFrame(dict(g=i // (i.size//8), w=w, a=a, y=y))
    if hazard:
        df["z"] = np.maximum(y, rng.binomial(1,.2,i.size))
    data = LongitudinalData.from_frame(df,baseline=["w"],treatment="a" if hazard else ["a"],
        outcome=["y","z"] if hazard else "y",id="g")
    args = dict(regimens={"zero":[0],"one":[1]},n_folds=1,random_state=0,
        treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
        node_bounds={1:(.065 if hazard else .03,1.)} if bound else None,
        cluster_variance="jackknife")
    if hazard:
        args.update(regimens={"one":[1]},horizons=[1],survival_model="hazard",
                    outcome_learner=LogisticRegression())
    args.update(options)
    return LTMLE(**args),data

def run(est,data):
    seen=[]
    ref=LTMLE.refit
    def trace(self,*a,**kw):
        x=ref(self,*a,**kw)
        seen.append(x)
        return x
    with warnings.catch_warnings(record=True) as ws, patch.object(LTMLE,"refit",trace):
        warnings.simplefilter("always")
        x=est.fit(data)
    return x,seen,[w.category.__name__ for w in ws]

if __name__=="__main__":
    for seed,h in [(90000,False),(412,True)]:
        for b in [True,False]:
            x,refs,ws=run(*case(seed,h,b))
            e=list(x.estimates.values())[0 if h else 1]
            fs=[list(z.fits.values())[0 if h else 1] for z in refs]
            print(seed,b,x.converged,e.psi,e.std_error,e.ci,e.inference,e.support.label,ws)
            print([(f.hazard.failure,f.hazard.bound_excludes_data) if h else
                   f.steps[0].fluctuation.failure for f in fs])
