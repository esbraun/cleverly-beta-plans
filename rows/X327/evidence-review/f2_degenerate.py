"""Finding 2: a binary outcome equal to the last treatment, exactly and nearly."""
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.dummy import DummyClassifier, DummyRegressor
from common import *
def panel(n=2000, flips=0, seed=0, balanced=False, noise=None):
    r = np.random.default_rng(seed)
    if balanced:
        a1 = np.tile([0,0,1,1], n//4); a2 = np.tile([0,1,0,1], n//4); w = np.repeat([0.,1.], n//2); l2 = w*0+np.tile(np.repeat([0.,1.],4), n//8)
    else:
        a1 = r.integers(0,2,n); a2 = r.integers(0,2,n); w = r.normal(size=n); l2 = r.normal(size=n)
    y = a2.astype(float)
    i = r.choice(n, flips, replace=False); y[i] = 1-y[i]
    return pd.DataFrame(dict(W=w,A1=a1,L2=l2,A2=a2,Y=y))
def tryfit(tag, d, names=(SECOND, MODIFIER, FIRST, CONTRAST), **s):
    try: r = fit(d, **s)
    except Exception as e: print(tag, type(e).__name__, str(e)[:300]); return
    for n in names:
        if n in r:
            dec = ""
            rd = r.repeats[0].reference_design
            if rd is not None and hasattr(rd,"decided"):
                q = rd.decided({n:1.}); dec = f" ev {q.events:.3g} sil {q.silent:.3g} rows {q.rows:.1f}"
            print(show(r[n], f"{tag} {n[:14]}"), dec)
def main():
    for flips in (0,1,2,5,20):
        tryfit(f"GLM flips={flips}", panel(flips=flips), family="binomial")
        tryfit(f"  insample f={flips}", panel(flips=flips), family="binomial", n_folds=1, names=(SECOND,CONTRAST))
    for feats in ((), ("A1",)):
        for nf in (1,5):
            tryfit(f"OLS bal {feats} k={nf}", panel(balanced=True), features=feats, family="gaussian", n_folds=nf,
              outcome_learner=LinearRegression(), regression_learner=LinearRegression(), treatment_learner=LogisticRegression(C=1e10))
            tryfit(f"Dummy bal {feats} k={nf}", panel(balanced=True), features=feats, family="gaussian", n_folds=nf,
              outcome_learner=DummyRegressor(), regression_learner=DummyRegressor(), treatment_learner=DummyClassifier(strategy="prior"))
    tryfit("clusters GLM", panel().assign(id=np.arange(2000)//5), family="binomial", id="id")
if __name__ == "__main__": main()
