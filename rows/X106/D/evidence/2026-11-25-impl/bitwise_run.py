"""Fit a set of dose-response configurations and pickle the numbers (run under each tree)."""
import pickle, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
import cleverly.estimators.dose_response as eng

warnings.simplefilter("ignore")
tile = sys.argv[2] if len(sys.argv) > 2 else None
if tile and hasattr(eng, "TILE_BYTES"):
    eng.TILE_BYTES = int(tile)

def frame(n, seed, binary):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 3))
    a = np.clip(1.5 + 0.6 * w[:, 0] + rng.normal(size=n), 0, 3)
    mu = 0.3 + 0.2 * a - 0.04 * a * a + 0.2 * w[:, 1]
    y = rng.binomial(1, 1 / (1 + np.exp(-(mu - 0.5)))).astype(float) if binary else mu + rng.normal(size=n)
    f = pd.DataFrame(w, columns=["W0", "W1", "W2"]); f["A"] = a; f["Y"] = y
    f["V"] = (w[:, 2] > 0).astype(float); f["wt"] = rng.uniform(0.5, 2, n)
    return f

configs = [
    dict(n=1000, seed=1, binary=True, strata=None, weights=None, cross_fit=True, nodes=2),
    dict(n=1337, seed=2, binary=False, strata=None, weights="wt", cross_fit=True, nodes=8),
    dict(n=2049, seed=3, binary=True, strata=["V"], weights=None, cross_fit=True, nodes=4),
    dict(n=777, seed=4, binary=False, strata=["V"], weights="wt", cross_fit=False, nodes=2),
]
out = []
for c in configs:
    f = frame(c["n"], c["seed"], c["binary"])
    curve = DoseResponse(doses=(0.8, 1.5, 2.2), bandwidths=(0.5, 0.8), support=(0.3, 2.7), nodes_per_piece=c["nodes"])
    est = DoseResponseTMLE(curve, outcome_learner=LogisticRegression(max_iter=1000) if c["binary"] else LinearRegression(),
                           treatment_learner=LogisticRegression(max_iter=1000), cross_fit=c["cross_fit"], random_state=0,
                           **({} if c["binary"] else dict(q_bounds=(-6.0, 7.0), fluctuation="linear")))
    kw = dict(outcome="Y", treatment="A", covariates=["W0", "W1", "W2"] + (c["strata"] or []), weights=c["weights"], strata=c["strata"])
    if not c["binary"]:
        pass
    r = est.fit(f, **kw)
    rec = {name: (e.psi, e.std_error, np.asarray(e.influence_curve).tobytes()) for name, e in r.estimates.items()}
    out.append(dict(est=rec, shift=r.quadrature_shift, support=[tuple(s.__dict__.values()) if hasattr(s, "__dict__") else s for s in r.pair_support], scores=r.scores, nodes=r.n_nodes))
pickle.dump(out, open(sys.argv[1], "wb"))
print("done", [o["nodes"] for o in out])
