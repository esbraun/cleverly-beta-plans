"""X106 G4 fixtures: the assessment's probe fixtures (refuters/probe.py) plus a guarded DR-TMLE fit."""
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression


def frame(case, n):
    rng = np.random.default_rng(4715)
    w = rng.normal(size=(n, 2))
    a = rng.binomial(1, expit(0.3 * w[:, 0] - 0.2 * w[:, 1]))
    continuous = case.startswith("continuous")
    y = (0.4 * a + 0.3 * w[:, 0] + rng.normal(size=n)) if continuous else rng.binomial(1, expit(-0.5 + 0.4 * a + 0.3 * w[:, 0]))
    f = pd.DataFrame(dict(Y=y, A=a, W0=w[:, 0], W1=w[:, 1]))
    opts = {}
    if case == "missingness":
        delta = rng.binomial(1, expit(0.7 + 0.15 * a + 0.2 * w[:, 1]))
        f["delta"] = delta
        f.loc[delta == 0, "Y"] = np.nan
        opts["delta"] = "delta"
    return f, opts, continuous


def fit(case, n):
    from cleverly.estimators import TMLE
    f, opts, continuous = frame(case, n)
    kw = dict(outcome_learner=LinearRegression() if continuous else LogisticRegression(max_iter=200),
              treatment_learner=LogisticRegression(max_iter=200), cross_fit=not continuous, n_folds=5,
              simultaneous=False, random_state=4715)
    if opts:
        kw["missingness_learner"] = LogisticRegression(max_iter=200)
    if case == "drtmle":
        from cleverly.estimators import DRTMLE
        return DRTMLE(estimands=["ate", "ey0", "ey1"], reduced_outcome_learner=LinearRegression(), reduced_mechanism_residual_learner=LinearRegression(), **kw).fit(f, outcome="Y", treatment="A", covariates=["W0", "W1"]).single()
    return TMLE(**kw).fit(f, outcome="Y", treatment="A", covariates=["W0", "W1"], **opts).single()
