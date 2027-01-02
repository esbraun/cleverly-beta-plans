import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators.tmle import TMLE
from cleverly.data import *
rng=np.random.default_rng(1); n=400
W=rng.normal(size=(n,2)); p=np.c_[np.ones(n),np.exp(W[:,0]),np.exp(1.2*W[:,1]-1)]; p/=p.sum(1)[:,None]
A=np.array([rng.choice(3,p=q) for q in p]); lab=np.array(["placebo","low","high"])[A]
Y=rng.binomial(1,.9,n); df=pd.DataFrame(dict(y=Y,a=lab,w1=W[:,0],w2=W[:,1]))
r=TMLE(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=False).fit(df,outcome="y",treatment="a",covariates=["w1","w2"])
r=list(r.values())[0] if hasattr(r,"values") and not hasattr(r,"estimates") else r
if not hasattr(r,"estimates"): r=r[0]
print(r.summary())
