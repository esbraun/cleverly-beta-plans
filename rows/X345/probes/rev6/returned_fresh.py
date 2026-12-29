"""Coverage of the att and atc intervals that the pair rule gives back (plan section 2.2, T3).

usage: returned.py LAW SHARD DRAWS   (cwd: a cleverly-tmle checkout on PYTHONPATH)

Three arms, a yes/no outcome, confounding by W.  Arm 2 has no event ("flat") or a risk like the
others ("vary"), with the same treatments, covariates and arm 0 and 1 outcomes in each pair of fits.
"""

import json
import sys
import warnings

import numpy as np
import pandas as pd
from cleverly.estimators.tmle import TMLE
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings("ignore")
LAWS = {  # n, folds, base log odds, effect of arm 1, effect of W, W in the treatment model
    "plain_600": (600, 5, -0.5, 0.5, 0.7, 0.6),
    "rare_600": (600, 5, -2.2, 0.8, 0.7, 0.6),
    "mine_400": (400, 5, 1.6, -0.9, 1.2, 1.5),
    "small_200": (200, 5, -0.5, 0.5, 0.7, 0.6),
    "strong_1200": (1200, 5, -0.5, 0.5, 1.0, 1.2),
    "insample_600": (600, 1, -0.5, 0.5, 0.7, 0.6),
}
name, shard, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
n, folds, base, effect, slope, tilt = LAWS[name]


def expit(x):
    return 1 / (1 + np.exp(-x))


def arms(w):
    score = np.exp(np.column_stack([0 * w, tilt * w, -tilt * w]))
    return score / score.sum(1, keepdims=True)


w, mass = np.polynomial.hermite_e.hermegauss(80)
mass = mass / mass.sum()
p = arms(w)
gain = expit(base + effect + slope * w) - expit(base + slope * w)
truth = {"att": mass @ (p[:, 1] * gain) / (mass @ p[:, 1]), "atc": mass @ (p[:, 0] * gain) / (mass @ p[:, 0])}
for r in range(shard, draws, 4):
    g = np.random.default_rng([9917, list(LAWS).index(name), r])
    x = g.normal(size=n)
    a = (g.random(n)[:, None] > np.cumsum(arms(x), axis=1)).sum(1)
    u = g.random(n)
    risk = expit(base + effect * (a == 1) + slope * x)
    for kind in ("flat", "vary"):
        y = (u < risk) | ((a == 2) & (kind == "flat"))
        f = pd.DataFrame(dict(A=a, W=x, Y=y.astype(int)))
        fit = TMLE(estimands=["att", "atc"], random_state=0, n_folds=max(folds, 2), cross_fit=folds > 1,
                   outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression())
        res = fit.fit(f, outcome="Y", treatment="A", covariates=["W"]).single()
        for t in ("att", "atc"):
            e = res[f"{t}[1.0 vs 0.0]"]
            se = float(e.plugin_std_error)
            print(json.dumps([name, kind, t, r, e.inference, float(e.psi), se,
                              bool(abs(e.psi - truth[t]) <= 1.959964 * se)]))
