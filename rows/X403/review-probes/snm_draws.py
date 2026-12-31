"""X403 finding 1: at two folds one split of a structural fit reads `supported`, where that split alone is refused.
Data seeds 0-2, n=2000, fit seed 0. Run with the library on PYTHONPATH."""
import hashlib, warnings
import numpy as np, pandas as pd
import cleverly
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean
from cleverly.estimators.serialize import dumps, loads
warnings.simplefilter("ignore")
COL=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]])
def make(R,K=2): return StructuralNestedMean({"always":1,"never":0},reference="never",outcome_learner=GLM(),treatment_learner=GLM(),random_state=0,n_folds=K,repeats=R)
print(cleverly.__file__)
for seed in range(3):
    rng=np.random.default_rng(seed); n=2000
    w=rng.normal(size=n); a=rng.binomial(1,.5,n); l=w+a+rng.normal(size=n); b=rng.binomial(1,.5,n)
    f=pd.DataFrame(dict(W=w,A1=a,L2=l,A2=b,Y=l+b+rng.normal(size=n)))
    try: make(1).fit(f,**COL); solo="fits"
    except Exception as x: solo=type(x).__name__
    r=make(11).fit(f,**COL)
    es=[e for d in r.repeats for e in d.estimates.values()]
    ci=sum(getattr(e,"ci",None) is not None for e in es)
    sup=sum(getattr(getattr(e,"support",None),"label","")=="supported" for e in es)
    g=loads(dumps(r)); names=list(r.estimates)
    def rep(q): return repr([(k,v.psi,v.ci,v.pvalue,v.support.row) for k,v in q.estimates.items()])+repr(q.covariance(names).tolist())+repr(dict(q.repeat_spread()))+str(q.summary())
    print("seed",seed,"solo:",solo,"| draws",len(es),"with CI",ci,"supported",sup,"| report digest",hashlib.sha256(rep(r).encode()).hexdigest()[:12],"after save/load same",rep(r)==rep(g))
    if not seed: print("  ",es[0])
