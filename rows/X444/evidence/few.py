"""24 clusters, 8 of them treated at visit 1. Plan (1, double the odds): df and coverage by estimator.

Run from a cleverly-tmle checkout: python few.py <seed> <samples>.
"""
import sys
import warnings

import numpy as np
import pandas as pd

from cleverly.interventions import Incremental
from cleverly.learners import GLM
from cleverly.longitudinal import IPSI, LTMLE, DynamicRegimen, ParametricGFormula

warnings.simplefilter("ignore")
X = lambda v: 1 / (1 + np.exp(-v))


def draw(r, clusters=24, treated=8, size=30):
    g = np.repeat(np.arange(clusters), size)
    u = r.normal(0, 0.7, clusters)[g]
    w = r.integers(0, 2, len(g))
    a = (g < treated).astype(int)
    l = r.binomial(1, X(-0.3 + 0.6 * a + 0.3 * w))
    b = r.binomial(1, X(-0.4 + 0.8 * l))
    y = r.binomial(1, X(-0.8 + 0.5 * a + 0.5 * l + 0.7 * b + u))
    return pd.DataFrame(dict(W=w, A=a, L=l, B=b, Y=y, g=g))


def truth():
    u = np.random.default_rng(0).normal(0, 0.7, 400000)
    t = 0
    for w in (0, 1):
        for l in (0, 1):
            pl = X(0.3 + 0.3 * w)
            p = X(-0.4 + 0.8 * l)
            q = 2 * p / (1 + p)
            for b in (0, 1):
                t += 0.5 * (pl if l else 1 - pl) * (q if b else 1 - q) * X(-0.3 + 0.5 * l + 0.7 * b + u).mean()
    return t


roles = dict(outcome="Y", treatment=["A", "B"], baseline=["W"], time_varying=[[], ["L"]], id="g")
plan = {"p": DynamicRegimen("p", (1, Incremental(2.0)))}
base = dict(random_state=1, simultaneous=False, treatment_learner=GLM(), outcome_learner=GLM())
if __name__ == "__main__":
    seed, n = int(sys.argv[1]), int(sys.argv[2])
    target = truth()
    out = {}
    for i in range(n):
        d = draw(np.random.default_rng([0x444, seed, i]))
        g = np.column_stack([np.full(len(d), 1 / 3), X(-0.4 + 0.8 * d.L)])
        for name, fit in (
            ("IPSI", lambda: IPSI(plan, n_folds=1, pseudo_learner=GLM(), **base).fit(d, **roles)),
            ("LTMLE", lambda: LTMLE(plan, n_folds=1, pseudo_learner=GLM(), **base).fit(d, treatment_probabilities=g, **roles)),
        ):
            e = fit().estimates["ey_regimen[p]"]
            lo, hi = e.plugin_interval
            out.setdefault(name, []).append((e.psi, e.std_error, e.reference_df, lo <= target <= hi, e.supplies_inference))
    for name, rows in out.items():
        psi, se, df, hit, shown = map(np.array, zip(*rows))
        print(f"{name}: {len(psi)} samples, truth {target:.4f}, mean {psi.mean():.4f}, SD {psi.std(ddof=1):.4f}, mean SE {se.mean():.4f}, df {np.median(df):.1f}, shown {int(shown.sum())}, covered {int(hit.sum())}")
