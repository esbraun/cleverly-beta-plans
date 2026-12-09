import sys, warnings, numpy as np, pandas as pd
sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X164/probes')
import _law5
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import Repeated
from cleverly.inference.sparse import influence_report
from cleverly.longitudinal import SDR
ex=_law5.expit
def draw(n, seed, b0=1.8):
    rng=np.random.default_rng(seed); w=rng.standard_normal(n); yp=np.zeros(n); ap=np.zeros(n); alive=np.ones(n,bool); c={"W":w}
    for t in range(1,6):
        l=rng.binomial(1,ex(0.3*w+0.6*yp-0.4*ap-0.2)).astype(float)
        a=rng.binomial(1,ex(b0+0.5*l+0.4*ap-0.3*w)).astype(float)
        y=rng.binomial(1,ex(-0.5+0.8*a+0.5*l+0.9*yp+0.3*w)).astype(float)
        c[f"L{t}"]=np.where(alive,l,np.nan); c[f"A{t}"]=np.where(alive,a,np.nan)
        keep=rng.binomial(1,1-ex(-3+0.5*l)).astype(bool)&alive; c[f"C{t}"]=np.where(alive,keep.astype(float),0.0); alive=keep
        c[f"Y{t}"]=np.where(alive,y,np.nan); yp,ap=y,a
    return pd.DataFrame(c)
for seed in (1,2):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r=SDR({"always":1}, n_folds=1,
          outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000),
          random_state=seed, simultaneous=False).fit(draw(2000,seed), outcome=Repeated([f"Y{t}" for t in range(1,6)]), **_law5.roles())
    for row in influence_report(r.estimates).rows:
        if row.name.endswith("t=5]"): print(seed, row.name, f"kish {row.kish:.0f} relsd {row.variance_rel_sd:.3f}")
