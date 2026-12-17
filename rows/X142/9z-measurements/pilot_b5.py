"""B5 traced pilot: per-cell bytes of a continuous MSM fit, from the slope in K at fixed n."""
import json, sys, tracemalloc, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.msm import MSM
import os, cleverly.fluctuation.node_arms as na
if os.environ.get('ONE_TILE'): na.TILE_BYTES = 2**40
if os.environ.get('SMALL_TILE'): na.TILE_BYTES = 2**20
ONLY = os.environ.get('ONLY', '').split(',')

def frame(n, strata):
    rng = np.random.default_rng(0)
    w = rng.normal(size=(n, 3)); v = rng.integers(0, strata, size=n)
    a = 0.5 * w[:, 0] + rng.normal(size=n)
    y = a + w.sum(axis=1) + 0.3 * v + rng.normal(size=n)
    return pd.DataFrame({"W0": w[:, 0], "W1": w[:, 1], "W2": w[:, 2], "V": v, "A": a, "Y": y})

def peak(n, strata, modifiers, options, npp):
    f = frame(n, strata)
    model = MSM.linear(doses=(-1.25, 1.25), modifiers=modifiers, nodes_per_piece=npp)
    est = TMLE(msm=model, outcome_learner=LinearRegression(),
               treatment_learner=LogisticRegression(max_iter=1000), q_bounds=(-30.0, 30.0),
               random_state=0, **options)
    args = dict(outcome="Y", treatment="A", treatment_kind="continuous",
                covariates=["W0", "W1", "W2", *(["V"] if strata > 1 else [])],
                **({"strata": ["V"]} if strata > 1 else {}))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        est.fit(f, **args)
        tracemalloc.start()
        try:
            r = est.fit(f, **args).single(); _, pk = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
    return pk, len(r.nuisance.msm.arms), len(model.terms)

CONFIGS = {
 "compact": (1, (), {}),
 "modifier": (1, ("W1",), {}),
 "strata3_mod2": (3, ("W1", "W2"), {}),
 "strata5": (5, (), {}),
 "fold_mod2": (1, ("W1", "W2"), {"cross_fit": True, "targeting_scheme": "fold"}),
 "insample_mod2": (1, ("W1", "W2"), {"cross_fit": False}),
}
n = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
out = {}
for name, (s, m, o) in CONFIGS.items():
    if ONLY != [''] and name not in ONLY: continue
    lo = peak(n, s, m, o, 4); hi = peak(n, s, m, o, 8)
    per_cell = (hi[0] - lo[0]) / (n * (hi[1] - lo[1]) * 8)
    out[name] = dict(K=(lo[1], hi[1]), p=lo[2], peaks=(lo[0], hi[0]), per_cell=round(per_cell, 2))
    print(name, out[name], flush=True)
json.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else "/dev/null", "w"), indent=1)
