import warnings
import numpy as np
import pandas as pd
from cleverly.longitudinal import DynamicRegimen,LTMLE
from sklearn.linear_model import LinearRegression,LogisticRegression

def data(g,n=1000,q=.02,p=.005,o=.4):
    w=g.uniform(size=n)
    a=g.binomial(1,.4,n)
    y=g.binomial(1,np.where((a==1)&(w>1-q),p,o))
    return pd.DataFrame(dict(W=w,A=a,Y=y))

def fit(f,q=.02,k=1,learner=None,**kw):
    rule=DynamicRegimen("rule",(lambda h:(h["W"]>1-q).astype(float),),rule_kind="known")
    return LTMLE({"never":0,"rule":rule},reference="never",outcome_learner=LinearRegression() if learner is None else learner,
        treatment_learner=LogisticRegression(),n_folds=k,random_state=387170011).fit(
        f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]],**kw)

if __name__=="__main__":
    f=data(np.random.default_rng([387170011,1,1,1,1]))
    print(f.Y[(f.W>.98)&(f.A==1)].tolist())
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        r=fit(f)
        for name,e in r.estimates.items():
            print(name,e.psi,e.inference,e.supplies_inference,e.ci if e.supplies_inference else None,e.support.label)
        print([str(w.message) for w in ws])

laws=[(400,.1,.05,.2),(1000,.02,.1,.2),(1000,.02,.005,.4),
      (1000,.05,.05,.3),(400,.5,.03,.2)]

def stream(j,b,i):
    return np.random.default_rng([387170011,j,b,i,9])

def flat(f,q):
    y=f.Y[(f.W>1-q)&(f.A==1)]
    return len(y)>0 and y.min()==y.max()

if __name__=="__main__":
    for j,(n,q,p,o) in enumerate(laws):
        a=q*.4
        print(j,(1-a*p)**n+(1-a*(1-p))**n-2*(1-a)**n,
              sum(flat(data(stream(j,2,i),n,q,p,o),q) for i in range(300)))
from cleverly.estimators.tmle import TMLE
from cleverly.interventions import Rule,Static

def point(f):
    return TMLE(interventions=[Rule(lambda d:(d["W"]>.98).astype(int),name="rule",rule_kind="known"),Static(0)],
        outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),
        cross_fit=False,random_state=387170011).fit(f,outcome="Y",treatment="A",covariates=["W"])
