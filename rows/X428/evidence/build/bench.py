import resource,time,warnings
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
rng=np.random.default_rng([721831,62])
n=100000
w=rng.normal(size=n)
a=rng.binomial(1,.4,n)
r=rng.binomial(1,.75,n)
y=rng.binomial(1,.002+.001*a,n)
d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan),Z=np.arange(n)//4))
warnings.simplefilter("ignore")
lr=LogisticRegression
est=TMLE(outcome_learner=lr(),treatment_learner=lr(),missingness_learner=lr(),
    cross_fit=False,estimands=("par","paf"),simultaneous=False,random_state=71)
t=time.process_time()
wall=time.perf_counter()
f=est.fit(d,treatment="A",outcome="Y",covariates=["W"],id="Z",delta="R").single()
print("events",sum(y*r),"cpu",time.process_time()-t,"wall",time.perf_counter()-wall,"peak MiB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
for k in ("par","paf"):
    print(k,f[k].psi,f[k]._added,f[k].ci)
