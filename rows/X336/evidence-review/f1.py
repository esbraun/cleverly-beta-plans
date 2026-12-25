"""Finding 1: the paired row of two scores at a shrinking distance."""
import sys
import numpy as np, pandas as pd
from common import *  # noqa
from scores import assess, frame, RISK
from scores import _jk1
from cleverly import ReplicateDesign
from cleverly.inference.replicate import replicate_variance

def run(kind, d, n=1200, seed=0):
    rng = np.random.default_rng(seed + 100)
    s = rng.uniform(0, 1, n)
    psu = np.arange(n) % 40
    if kind == "rounding noise":
        z = s + d * rng.normal(size=n)
    elif kind == "one unit differs":
        z = s + d * rng.normal(size=n) * (psu == 0)
    elif kind == "six units differ":
        z = s + d * rng.normal(size=n) * (psu < 6)
    elif kind == "scaled":
        z = s * (1 + d) + 0.
    data = frame(s, z=z, seed=seed)
    cols = pd.DataFrame(_jk1(data["psu"].to_numpy()), columns=[f"r{j}" for j in range(40)])
    rep = ReplicateDesign(tuple(cols), "JK1")
    out = []
    for extra in ({"replicates": rep, "weights": "wt"}, {"cluster": "psu"}):
        try:
            r = assess(pd.concat([data, cols], axis=1) if "replicates" in extra else data, **extra)
            e = next(v for k, v in r.estimates.items() if "[S - Z]" in k)
            out.append(e)
        except Exception as x:
            out.append(x)
    return out

for kind in ("rounding noise", "one unit differs", "six units differ", "scaled"):
    print(kind)
    for d in [1e-2, 1e-4, 1e-5, 6e-6, 4e-6, 3e-6, 2e-6, 1e-6, 3e-7, 1e-7, 1e-8, 1e-10]:
        row = f"  d={d:7.0e}"
        for e in run(kind, d):
            if isinstance(e, Exception):
                row += f" | {type(e).__name__}: {str(e)[:70]}"
            else:
                row += " | " + describe(e)
        print(row, flush=True)
