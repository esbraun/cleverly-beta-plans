import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
frame, truth = make_longitudinal(n=2000, seed=3)
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
df = frame.copy(); df["A1"] = (df.W1 > 0).astype(float)
print("W1 sd", df.W1.std(), "W1 range", df.W1.min(), df.W1.max())
lr = LogisticRegression(max_iter=1000).fit(df[["W1", "W2"]], df.A1); p = lr.predict_proba(df[["W1","W2"]])[:,1]
print("coef", lr.coef_, "p range", p.min(), p.max(), "P(A1=obs) min", np.where(df.A1==1, p, 1-p).min())
for nf in (1, 2):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=nf, random_state=0, **kw).fit(df, **spec)
    k = "ate_regimen[always vs never]"
    print(nf, {kk: round(r[kk].psi,4) for kk in r}, r[k].std_error, r[k].support.label, [type(x.message).__name__ for x in w])
    s = r.summary(); i = s.find("What each plan"); print(s[i:i+420])
print("truth", truth)
