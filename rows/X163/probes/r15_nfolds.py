import warnings; warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
f, _ = make_longitudinal(n=200, seed=3)
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
for n, k in [(12, 20), (30, 40), (200, 250)]:
    try:
        r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=k, **kw).fit(f.iloc[:n], outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
        print(n, k, "OK", r["ate_regimen[always vs never]"].psi)
    except Exception as e: print(n, k, type(e).__name__, str(e)[:200])
r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=250, **kw).fit(f, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
fo = r.folds; print(type(fo).__name__, [a for a in dir(fo) if not a.startswith("_")][:20])
import numpy as np
try: print("n_folds attr", getattr(fo, "n_folds", None), "config", r.config.n_folds if hasattr(r.config, "n_folds") else None)
except Exception as e: print(e)
s = r.summary(); print([l for l in s.splitlines() if "fold" in l.lower()])
