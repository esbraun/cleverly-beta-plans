"""Run directly, one thread. Prefix of scope set c, law 0."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE

def fit(i, law=(8000,.0125,.99,.95), seed=3532, key=0, repeats=1, folds=5,
        targets=("rr","or","ate"), fixed=False, known=False, **kwargs):
    n,g,b,a = law
    r = np.random.default_rng([seed,key,i])
    W = r.binomial(1,.5,n)
    A = r.binomial(1,g,n)
    if fixed:
        from sklearn.dummy import DummyClassifier
        A = r.permutation((np.arange(n)<round(n*g)).astype(int))
    Y = r.binomial(1,np.where(A,a,b))
    def lr():
        return LogisticRegression(C=1e6,max_iter=500)
    if known:
        kwargs["treatment_probabilities"]=np.column_stack((np.full(n,1-g),np.full(n,g)))
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        res = TMLE(outcome_learner=lr(), treatment_learner=None if known else DummyClassifier(strategy="prior") if fixed else lr(), n_folds=folds,
                   simultaneous=False, random_state=i, estimands=targets,
                   **({"repeats":repeats} if repeats>1 else {})).fit(
            pd.DataFrame(dict(Y=Y,A=A,W=W)),outcome="Y",treatment="A",covariates=["W"],**kwargs)
    e = next(e for k,e in res.single().estimates.items() if k.startswith("rr"))
    return e, [w.category.__name__ for w in ws], res, (W,A,Y)

if __name__=="__main__":
    f = Path(__file__).with_suffix(".csv")
    if not f.exists():
        f.write_bytes(b"i,label,shown,low,high,warnings\n")
    for i in range(len(pd.read_csv(f)),1000):
        e,w,*_ = fit(i)
        l,h = e.plugin_interval
        with f.open("a",newline="") as out:
            print(i,e.support.label,int(e.supplies_inference),l,h,"+".join(w),sep=",",file=out)
    d = pd.read_csv(f)
    for key,x in d.groupby(["label","shown"]):
        print(key,len(x),(x.low>.95/.99).sum(),(x.high<.95/.99).sum())
