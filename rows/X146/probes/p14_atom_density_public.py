"""X146 probe 14 (from findings review 2): public TMLE MTP with ratio="density" and dose_atoms on the swapped path (X146-F8)."""
"""Review 2: public TMLE MTP on a dose whose every row is one of two declared atoms."""
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
rng = np.random.default_rng(0)
n = 4000
W = rng.normal(size=n)
p1 = 1 / (1 + np.exp(-(1.2 + W)))
A = np.where(rng.uniform(size=n) < p1, 1.0, 0.0)
ex=lambda z:1/(1+np.exp(-z)); Y = rng.binomial(1, ex(-0.5 + 1.5 * A + 0.5 * W)).astype(float)
f = pd.DataFrame(dict(W=W, A=A, Y=Y))
# Shift(1, cap=1): 0 -> 1, 1 stays: E[Y(1)] = 0.5 + 0.3 E[W] ~ 0.5
Wb=np.random.default_rng(9).normal(size=10**6); truth = ex(-0.5+1.5+0.5*Wb).mean()
for name, tl in [("logistic", LogisticRegression()), ("default", None)]:
    kw = dict(policies=[Shift(1.0, cap=1.0, name="up")], outcome_learner=LogisticRegression(), random_state=0, ratio="density")
    if tl is not None:
        kw["treatment_learner"] = tl
    try:
        r = TMLE(**kw).fit(f, outcome="Y", treatment="A", covariates=["W"], dose_atoms=(0.0, 1.0))
        print(name, "OK"); print(r.to_frame().to_string()[:1500])
    except Exception as e:
        print(name, "FAIL", type(e).__name__, str(e)[:400])
print("truth E[Y(up)] about", truth, "; E[Y] obs", Y.mean().round(3))
