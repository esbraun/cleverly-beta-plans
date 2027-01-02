"""Ordinary TMLE, one-step targeting under a declared stopping rule: 240 rows against 240 + 60 of weight 0.

Prints |move of the ATE| in SE on 12 samples, as shipped and with the rule's units read from positive rows."""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.fluctuation import _score as sc

warnings.simplefilter("ignore")
lr = LogisticRegression(C=np.inf, max_iter=5000, tol=1e-10)


def moves(rule):
    out = []
    for i in range(12):
        r = np.random.default_rng([77, i])
        n = 240
        w = r.normal(size=n)
        a = r.binomial(1, 1 / (1 + np.exp(-1.2 * w)))
        y = r.binomial(1, 1 / (1 + np.exp(-0.5 + a * 0.6 + w + 0.8 * a * w * w)))
        d = pd.DataFrame(dict(Y=y, A=a, W=w, wt=1.0 + np.arange(n) % 3))
        e = pd.concat([d, d.iloc[:60].assign(wt=0.0)], ignore_index=True)
        u, v = (
            TMLE(outcome_learner=lr, treatment_learner=lr, cross_fit=False, stopping=rule,
                 targeting="one_step", random_state=1, simultaneous=False)
            .fit(x, outcome="Y", treatment="A", covariates=["W"], weights="wt").single().estimates["ate"]
            for x in (d, e)
        )
        out.append(abs(u.psi - v.psi) / u.std_error)
    return ["%.1e" % x for x in out]


for rule in ("scaled_var", "sample_size"):
    print("shipped", rule, moves(rule))
context, units, keep = TMLE._stop_context, sc.unit_influence, {}


def remember(self, data, nuisance):
    keep["rows"] = np.asarray(data.weights) > 0
    return context(self, data, nuisance)


def masked(c, u):
    k = keep["rows"]
    if len(c) != len(k) or k.all():
        return units(c, u)
    return units(c[k] * (k.sum() / len(c)), None if u is None else u[k])


TMLE._stop_context, sc.unit_influence = remember, masked
for rule in ("scaled_var", "sample_size"):
    print("masked", rule, moves(rule))
