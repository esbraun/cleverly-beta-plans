# X345 review finding: the tolerance reads the stratum's own largest value, plan 2.2 says the fit's.
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.estimators import TMLE,AdaptiveIPTW
r=np.random.default_rng(1); n=800
w=r.normal(size=n);v=r.integers(0,2,n);a=r.integers(0,2,n)
before=r.choice([.1+.2,.3],n); after=np.full(n,.3)       # no change in stratum 1, up to rounding
y=np.where(v==1,before-after,r.gamma(2,2.5,n))
d=pd.DataFrame(dict(W=w,V=v,A=a,Y=y))
print("stratum 1 values",np.unique(y[v==1]))
f=TMLE(estimands=("ey0","ey1","ate"),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=1,q_bounds=(0,200.)).fit(d,outcome="Y",treatment="A",covariates=["W","V"],strata="V").single()
for k,e in f.estimates.items(): print(k,e.inference,e.psi,e.curve_std_error,e.support.label)
