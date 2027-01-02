"""Fixed performance fixture. Run once per process with one BLAS thread."""
import resource, time, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
n=100000
rng=np.random.default_rng(742601164)
w=rng.normal(size=n)
a=rng.binomial(1,1/(1+np.exp(-0.45*w)))
r=rng.binomial(1,1/(1+np.exp(-1.5+0.45*w-0.2*a)))
y=np.zeros(n)
for j in (0,1):
    # Tails with no events force long prefix scans in both arms.
    ids=np.flatnonzero((r==1)&(a==j)&(abs(w)<.1))
    y[rng.choice(ids,4+j,replace=False)]=1
d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan)))
def lr():return LogisticRegression(C=1e6,max_iter=500)
fit=TMLE(outcome_learner=lr(),treatment_learner=lr(),missingness_learner=lr(),
         cross_fit=False,random_state=49127,simultaneous=False,
         estimands=("ey0","ey1","ate","rr","or","ey_obs","paf","par"))
with warnings.catch_warnings(record=True) as caught:
    cpu=time.process_time()
    start=time.perf_counter()
    f=fit.fit(d,treatment="A",outcome="Y",delta="R",covariates=["W"]).single()
    elapsed=time.perf_counter()-start
    cpu=time.process_time()-cpu
peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
print(n,int(r.sum()),int(y.sum()),sorted({w.category.__name__ for w in caught}))
for name,e in f.estimates.items():print(name,e.psi,e._added)
print("seconds",round(elapsed,5),"CPU seconds",round(cpu,5),"peak MiB",round(peak,3))
