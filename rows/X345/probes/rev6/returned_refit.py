"""Bands and cluster jackknife of the intervals that the pair rule gives back (plan section 5).

usage: returned_refit.py MODE SHARD DRAWS   (MODE band or jackknife; cwd: a cleverly-tmle checkout)

The laws and the paired arm 2 are those of returned.py (plain_600).  The pair rule is put in memory for
this design only, as in the second round of the challenge.  The jackknife has 30 clusters of 20 rows
that share a part of W and of the outcome risk.
"""

import inspect
import json
import sys
import textwrap
import warnings

import numpy as np
import pandas as pd
from cleverly.estimators.tmle import TMLE
from cleverly.inference.multiplier import simultaneous_bands
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings("ignore")
mode, shard, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
old = TMLE._estimates_for
src = textwrap.dedent(inspect.getsource(old))
assert src.count("read = recorded if recorded is not None else frozenset(codes)") == 1
src = src.replace(
    "read = recorded if recorded is not None else frozenset(codes)",
    "read = frozenset((0, 1 if '[1.' in estimate.name else 2))",
)
space = old.__globals__.copy()
exec(src, space)
TMLE._estimates_for = space["_estimates_for"]
n, base, effect, slope, tilt, shared = 600, -0.5, 0.5, 0.7, 0.6, 0.5 * (mode == "jackknife")


def expit(x):
    return 1 / (1 + np.exp(-x))


def arms(w):
    score = np.exp(np.column_stack([0 * w, tilt * w, -tilt * w]))
    return score / score.sum(1, keepdims=True)


x, m = np.polynomial.hermite_e.hermegauss(80)
m = m / m.sum()
w, b = (v.ravel() for v in np.meshgrid(x, x))
mass, p = np.outer(m, m).ravel(), arms(w)
gain = expit(base + effect + slope * w + shared * b) - expit(base + slope * w + shared * b)
truth = {"att": mass @ (p[:, 1] * gain) / (mass @ p[:, 1]), "atc": mass @ (p[:, 0] * gain) / (mass @ p[:, 0])}
for r in range(shard, draws, 4):
    g = np.random.default_rng([3450, mode == "band", r])
    group = np.repeat(np.arange(30), 20)
    x = g.normal(size=n)
    if shared:
        x = np.sqrt(0.8) * x + np.sqrt(0.2) * g.normal(size=30)[group]
    lift = shared * g.normal(size=30)[group]
    a = (g.random(n)[:, None] > np.cumsum(arms(x), axis=1)).sum(1)
    risk = expit(base + effect * (a == 1) + slope * x + lift)
    u = g.random(n)
    for kind in ("flat", "vary"):
        y = (u < risk) * ((a != 2) | (kind == "vary"))
        f = pd.DataFrame(dict(A=a, W=x, Y=y.astype(int), c=group))
        extra = dict(cluster_variance="jackknife") if shared else {}
        fit = TMLE(estimands=["att", "atc"], random_state=0, n_folds=5, outcome_learner=LogisticRegression(),
                   treatment_learner=LogisticRegression(), **extra)
        ids = dict(id="c") if shared else {}
        res = fit.fit(f, outcome="Y", treatment="A", covariates=["W"], **ids).single()
        if shared:
            for t in ("att", "atc"):
                e = res[f"{t}[1.0 vs 0.0]"]
                lo, hi = e.ci if e.supplies_inference else (np.nan, np.nan)
                print(json.dumps([kind, t, r, e.inference, float(e.psi), float(e.plugin_std_error), float(hi - lo), bool(lo <= truth[t] <= hi)]))
        else:
            names = [f"{t}[1.0 vs 0.0]" for t in truth]
            joint = simultaneous_bands({n: res[n] for n in names}, random_state=r)
            bands = joint.bands
            held = [n in bands and bands[n][0] <= truth[t] <= bands[n][1] for t, n in zip(truth, names)]
            print(json.dumps([kind, r, sorted(bands), joint.critical_value, all(held)]))
