import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE

def law(n, seed=0, cont=False):
    rng = np.random.default_rng(seed)
    w1 = rng.normal(size=n); w2 = rng.binomial(1, 0.4, size=n).astype(float)
    a = np.clip(2.5 + 0.6 * w1 - 0.5 * w2 + rng.normal(size=n), -1.5, 6.5)
    lin = -0.5 + 0.6 * np.sin(a) + 0.5 * w1 - 0.4 * w2
    y = (lin + rng.normal(size=n)) if cont else rng.binomial(1, 1 / (1 + np.exp(-lin))).astype(float)
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y})

CURVE = DoseResponse(doses=[1.0, 2.5, 4.0], bandwidths=[0.8, 1.2], support=(0.5, 4.5))

def est(**kw):
    base = dict(outcome_learner=make_pipeline(PolynomialFeatures(3), LogisticRegression(max_iter=20000, tol=1e-12)),
                treatment_learner=LogisticRegression(max_iter=20000, tol=1e-12), density_bins=10, random_state=0)
    base.update(kw)
    return DoseResponseTMLE(kw.pop("curve", CURVE) if "curve" in kw else CURVE, **{k: v for k, v in base.items() if k != "curve"})

def fit(frame, cov=("W1", "W2"), y="Y", a="A", **kw):
    return est(**kw).fit(frame, outcome=y, treatment=a, covariates=list(cov), **{k: v for k, v in {}.items()})

def vec(r):
    return np.array([[r[k].psi, r[k].std_error] for k in r])
