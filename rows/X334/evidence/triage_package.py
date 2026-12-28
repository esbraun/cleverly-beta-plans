import sys,time,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Incremental
n,p1,p0,g=20000,.0091,.00091,.5
s=int(sys.argv[1]);R=int(sys.argv[2])
m=lambda d:d*g/(d*g+1-g)
rows=[]
for i in range(R):
    rng=np.random.default_rng([s,i]);W=rng.normal(size=n);A=rng.binomial(1,g,n)
    Y=rng.binomial(1,np.where(A==1,p1,p0))
    f=pd.DataFrame(dict(Y=Y,A=A,W=W,g0=1-g,g1=g))
    r=TMLE(outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),cross_fit=False,simultaneous=False,incremental=[Incremental(1.0),Incremental(2.0)],estimands=None,random_state=0).fit(f,outcome="Y",treatment="A",covariates=["W"],treatment_probabilities={0:"g0",1:"g1"}).single()
    k=[k for k in r.estimates if "ate" in k or "vs" in k]
    e=r.estimates[k[0]]
    if i==0: print(list(r.estimates),k,e.interval_scale,e.psi,e.std_error,e.ci,e.support,file=sys.stderr)
    tr=(m(2.)-g)*(p1-p0);lo,hi=e.ci;rows.append((lo>tr,hi<tr,abs(e.psi-tr)>1.96*e.std_error))
a=np.array(rows).mean(0);print("low miss,high miss, wald miss",a,"MOVER cov",1-a[0]-a[1],R)
