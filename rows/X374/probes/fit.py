import warnings
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
from cleverly.msm import MSM

from sklearn.base import ClassifierMixin, BaseEstimator
class Pilot(ClassifierMixin,BaseEstimator):
    def fit(self,X,y,sample_weight=None):
        self.classes_=np.arange(2)
        return self
    def predict_proba(self,X):
        p=np.where(np.asarray(X)[:,1]==2,.004,.25)
        return np.column_stack([1-p,p])

def design(a,w):
    return float(a)*np.eye(3)[w.V.to_numpy().astype(int)]

def fit(seed, rule='scaled_var', iterate='best', bound=.5, **kw):
    rng=np.random.default_rng(seed)
    n=400
    v=rng.integers(0,3,n)
    x=rng.normal(size=n)
    a=rng.binomial(1,.5,n)
    y=rng.binomial(1,kw.pop('risk',.3),n)
    df=pd.DataFrame(dict(V=v,X=x,A=a,Y=y))
    cols=kw.pop("cols",{})
    df["C"]=np.arange(n)//2
    df["W"]=(np.arange(n)%11!=0).astype(float)
    if kw.pop("reverse",False): df=df.iloc[::-1].reset_index(drop=True)
    opt=dict(msm=MSM(design=design,terms=tuple("abc"),design_kind="known"),
        outcome_learner=Pilot(),
        treatment_learner=DummyClassifier(),n_folds=5,random_state=17,
        simultaneous=False,max_iter=500,step_bound=bound,iterate=iterate,stopping=rule)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        r=TMLE(**(opt|kw)).fit(df,outcome="Y",treatment="A",covariates=["V","X"],**cols).single()
    f=next(iter(r.fluctuations.values()))
    return f,r,ws

if __name__=='__main__':
    for rule in ('scaled_var','relative','sample_size'):
        for mode in ('best','last'):
            f,r,w=fit(937409101,rule,mode)
            e=list(r.estimates.values())[-1]
            print(rule,mode,f.n_iter,f.best_iterate,f.converged,f.failure,f.rule_ratio)
            print(e.psi,e.ci,e.support.label)
            print([str(i.message)[:140] for i in w])
