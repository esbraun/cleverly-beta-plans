import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
f, _ = make_longitudinal(n=4000, seed=3)
rng = np.random.default_rng(0)
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
f["R"] = pd.Categorical(rng.integers(1, 6, len(f)) * 10)  # region codes 10..50
def fit(g, base):
    r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=1, random_state=0, **kw).fit(g, baseline=base, **spec)
    return r["ate_regimen[always vs never]"].psi, r.data.history_names(1) if hasattr(r.data, "history_names") else None
print("category of int codes", fit(f, ["W1", "W2", "R"]))
d = pd.get_dummies(f["R"], prefix="R", drop_first=True, dtype=float); g = pd.concat([f, d], axis=1)
print("explicit dummies     ", fit(g, ["W1", "W2", *d.columns]))
g2 = f.copy(); g2["R"] = g2["R"].astype(float); print("float codes          ", fit(g2, ["W1", "W2", "R"]))
