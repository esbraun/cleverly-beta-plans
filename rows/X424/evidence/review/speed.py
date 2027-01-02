# Time of the variance step on large samples. Compare two library sources.
import time,warnings,numpy as np,pandas as pd; warnings.simplefilter("ignore")
from unittest.mock import patch
from sklearn.linear_model import LogisticRegression as L
from cleverly.estimators import TMLE
from cleverly.inference import _hidden as H, results as R
T=[0.]; o=H.observed_variance
def f(*a,**k):
    s=time.time(); r=o(*a,**k); T[0]+=time.time()-s; return r
H.observed_variance=f
for n,rate in ((20000,.0005),(100000,.0001),(100000,.05)):
    g=np.random.default_rng([424,n]); x=g.normal(size=(n,3)); a=g.binomial(1,1/(1+np.exp(-x[:,0]))); y=g.binomial(1,rate*np.exp(.3*x[:,1]))
    T[0]=0; s=time.time(); e=TMLE(outcome_learner=L(),treatment_learner=L(),cross_fit=False,simultaneous=False,random_state=1,estimands=("par","paf")).fit(pd.DataFrame(dict(x=x[:,0],z=x[:,1],v=x[:,2],A=a,Y=y)),outcome="Y",treatment="A",covariates=["x","z","v"]).single()["paf"]
    print(n,rate,y.sum(),"fit %.1fs, variance %.1fs"%(time.time()-s,T[0]),e.ci,flush=True)
