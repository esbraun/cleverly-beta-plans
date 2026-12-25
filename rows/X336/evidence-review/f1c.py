"""Finding 1: how far the shown standard error of the paired row is from its limit, by distance."""
import sys
import numpy as np, pandas as pd
from common import describe
from scores import assess, frame, _jk1
from cleverly import ReplicateDesign

def fit(kind, d, scale, seed, n=1200):
    rng = np.random.default_rng(seed + 100)
    s = rng.uniform(0.0, 1.0, n); psu = np.arange(n) % 40
    held = {"all units": 40, "six units": 6, "three units": 3}[kind]
    data = frame(s, z=s + d * rng.normal(size=n) * (psu < held), seed=seed)
    cols = pd.DataFrame(_jk1(psu), columns=[f"r{j}" for j in range(40)])
    out = []
    for r in (dict(replicates=ReplicateDesign(tuple(cols), "JK1"), weights="wt"), dict(cluster="psu")):
        res = assess(pd.concat([data, cols], axis=1) if "weights" in r else data, scale, **r)
        out.append(next(v for k, v in res.estimates.items() if "[S - Z]" in k))
    return out
for scale in ("difference", "log_ratio"):
    for kind in ("all units", "six units", "three units"):
        for seed in range(2):
            ref = [np.sqrt(e.variance) / 1e-3 for e in fit(kind, 1e-3, scale, seed)]
            rows = ["", ""]
            for d in 10.0 ** -np.arange(4, 13.1, 0.5):
                for i, e in enumerate(fit(kind, d, scale, seed)):
                    rows[i] += f" {np.sqrt(e.variance)/d/ref[i]:5.2f}{'' if e.supplies_inference else 'w'}"
            for i, name in enumerate(("rep", "clu")):
                print(f"{scale:10s} {kind:11s} {seed} {name}", rows[i], flush=True)
