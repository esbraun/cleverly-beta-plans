"""Time one in-sample fit and the off-zero sweep. Run in a fresh process per checkout."""
from time import perf_counter, process_time
import resource
import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity.missingness import missingness_tilt

def peak():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024

def learner():
    return LogisticRegression(C=1e6,max_iter=500)

rng=np.random.default_rng(79354121)
n=100_000
w=rng.normal(size=n)
a=rng.binomial(1,1/(1+np.exp(-.5*w)))
r=rng.binomial(1,.9,size=n)
y=np.zeros(n)
for arm,count in ((0,4),(1,5)):
    eligible=np.flatnonzero((a==arm)&(r==1))
    y[rng.choice(eligible,count,replace=False)]=1
d=pd.DataFrame({"A":a,"W":w,"R":r,"Y":np.where(r,y,np.nan)})
print("rows, events, missing",n,int(d.Y.sum()),d.Y.isna().sum(),flush=True)
with warnings.catch_warnings(record=True) as seen:
    warnings.simplefilter("always")
    print("peak before MiB",peak())
    t0,c0=perf_counter(),process_time()
    f=TMLE(outcome_learner=learner(),treatment_learner=learner(),missingness_learner=learner(),
           cross_fit=False,simultaneous=False,random_state=79354121,estimands=("par","paf")).fit(
           d,outcome="Y",delta="R",treatment="A",covariates=["W"]).single()
    t1,c1=perf_counter(),process_time()
    print("fit wall CPU peak MiB",t1-t0,c1-c0,peak(),flush=True)
    sweep=missingness_tilt(f,[2.])
    t2,c2=perf_counter(),process_time()
    print("tilt wall CPU cumulative peak MiB",t2-t1,c2-c1,peak())
    print("total wall CPU",t2-t0,c2-c0)
    print("points",f["par"].psi,f["paf"].psi)
    print(sweep.to_frame().to_string(index=False))
    print("warnings",sorted({w.category.__name__ for w in seen}))
