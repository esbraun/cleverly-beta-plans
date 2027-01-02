import warnings,sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import CTMLE
from cleverly.estimators import ctmle as m
warnings.simplefilter("ignore")
lr=LogisticRegression(C=np.inf,max_iter=5000,tol=1e-11)
def go(i,rep=False,**k):
        r=np.random.default_rng([78,i]); n=240
        w=r.normal(size=n); v=r.normal(size=n); a=r.binomial(1,1/(1+np.exp(-1.2*w+.3*v)))
        y=r.binomial(1,1/(1+np.exp(-.5+a*.6+w+.8*a*w*w-.3*v)))
        d=pd.DataFrame(dict(Y=y,A=a,W=w,V=v,wt=1.0+(np.arange(n)%3)))
        e=pd.concat([d,d.iloc[:60].assign(wt=0.0)],ignore_index=True)
        out=[]
        for x in (d,e):
            f=CTMLE(outcome_learner=lr,treatment_learner=lr,random_state=1,simultaneous=False,strategy="ordered",ordering=("W","V"),selection_folds=2,selection_split=np.arange(len(x))%2,cross_fit=False,estimands=("ate",),**k).fit(x,outcome="Y",treatment="A",covariates=["W","V"],weights="wt").single()
            z=f.extra["ctmle"]; out.append(z)
            if rep: print(f.data.treatment[:5], z.folds if hasattr(z,"folds") else "")
        a,b=out
        print(i,k,a.selected,b.selected,(b.cv_risk/a.cv_risk).round(4),a.target_solves,b.target_solves)
from cleverly.learners.crossfit import Folds
m.make_folds=lambda n,v,*a,**k: Folds(np.arange(n)%v,v)
for i in range(6): go(i); go(i,stopping="sample_size",targeting="one_step"); go(i,stopping="scaled_var",targeting="one_step")

