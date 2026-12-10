"""Shared law for X173 probes (F6 copy: adds the binary ``intercept``, default -0.2 as in the probes).

W ~ N(0, I_p), A | W ~ Bernoulli(expit(0.4 W1 - 0.3 W2)), Y = 0.5 A + W1 - 0.5 W2 + N(0, 1)
(``kind="gaussian"``) or Y ~ Bernoulli(expit(-0.2 + 0.5 A + 0.5 W1 - 0.4 W2)) (``"binary"``).
``pcoef`` sets the propensity coefficients (power probes use a strongly confounded law).
Linear and logistic regressions are correctly specified for the outcome and the treatment.
"""

import numpy as np
import pandas as pd


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def frame(n, seed, *, kind="gaussian", p=2, bounded=False, pcoef=(0.4, -0.3), intercept=-0.2):
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((n, p))
    a = (rng.uniform(size=n) < expit(pcoef[0] * w[:, 0] + pcoef[1] * w[:, 1])).astype(int)
    if kind == "gaussian":
        y = 0.5 * a + w[:, 0] - 0.5 * w[:, 1] + rng.standard_normal(n)
        if bounded:
            y = np.clip(y, -5.0, 5.0)
    else:
        y = (rng.uniform(size=n) < expit(intercept + 0.5 * a + 0.5 * w[:, 0] - 0.4 * w[:, 1])).astype(float)
    f = pd.DataFrame(w, columns=[f"W{j + 1}" for j in range(p)])
    f["A"] = a
    f["Y"] = y
    return f


def study(f):
    from cleverly import CausalStudy, PointTreatment

    cov = [c for c in f.columns if c.startswith("W")]
    return CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=cov))


def fit(f, *, kind="gaussian", cross_fit=False, estimand=None, seed=1, outcome=None, treatment=None, **kw):
    from cleverly import ATE
    from sklearn.linear_model import LinearRegression, LogisticRegression

    if outcome is None:
        outcome = LinearRegression() if kind == "gaussian" else LogisticRegression(C=1e6, max_iter=2000)
    if treatment is None:
        treatment = LogisticRegression(C=1e6, max_iter=2000)
    return study(f).estimate(estimand or ATE(), outcome_learner=outcome, treatment_learner=treatment,
                             cross_fit=cross_fit, random_state=seed, **kw)
