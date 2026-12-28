"""X194: labels with outcomes missing at random, and a smooth policy on a bounded continuous outcome."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import *
import cleverly, inspect
rng = np.random.default_rng(3); n = 1500
f = pd.DataFrame(rng.uniform(-1, 1, (n, 2)), columns=["W1", "W2"]); p = 1 / (1 + np.exp(-f.W1))
f["A"] = rng.binomial(1, p); f["Y"] = rng.binomial(1, .3 + .2 * f.A + .1 * f.W2).astype(float); f["D"] = rng.binomial(1, .85, n); f.loc[f.D == 0, "Y"] = np.nan
s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"), missingness="D"))
for q in (ATE(), cleverly.RiskRatio()):
    e = next(iter(s.identify(q).estimate(method="riesz_tmle", outcome_learner=LogisticRegression(), random_state=1).estimates.values())); print(type(q).__name__, e.support.label, e.support.row, e.inference)
