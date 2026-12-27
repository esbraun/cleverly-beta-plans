import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from collections import Counter
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
for n,k in ((300,6),(1500,20)):
  for sch in ("pooled","fold"):
    for sc in ("difference","log_ratio"):
        c=Counter()
        for s in range(20):
            r=np.random.default_rng(s);V=np.zeros(n);V[r.choice(n,k,False)]=1;W=r.normal(size=n);A=r.binomial(1,.5,n)
            f=pd.DataFrame(dict(Y=r.binomial(1,.4+.1*A),A=A,V=V,W=W))
            try:
                TMLE(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),n_folds=5,random_state=s,simultaneous=False,effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),sc),targeting_scheme=sch).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single(); c["ok"]+=1
            except Exception as e: c[type(e).__name__+": "+str(e)[:200]]+=1
        print(n,k,sch,sc,dict(c))
