"""The same step through a ratio on the log scale, on main. Usage: logratio.py R"""

import sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
import pole, cover as c


def one(a):
    name, i = a
    l = pole.LAWS[name]
    q = np.array(l["q"])
    pw = np.array(l["pw"])
    g = np.array(l["g"])
    B, M1 = q[0] @ pw, q[1] @ pw
    O = (q[0] * (1 - g) + q[1] * g) @ pw
    rng = np.random.default_rng([424, 5502, list(pole.LAWS).index(name), i])
    n = l["n"]
    w = rng.choice(2, n, p=pw)
    A = rng.binomial(1, g[w])
    r = rng.binomial(1, np.array(l["pi"])[A, w])
    y = np.where(r, rng.binomial(1, q[A, w]), np.nan)
    d = pd.DataFrame(dict(A=A, R=r, Y=y, W=w))
    out = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = (
            c.TMLE(
                outcome_learner=c.ix(),
                treatment_learner=c.lr(),
                missingness_learner=c.ix(),
                cross_fit=False,
                simultaneous=False,
                random_state=1,
                estimands=("ey0", "ey1", "ey_obs", "rr"),
            )
            .fit(d, delta="R", outcome="Y", treatment="A", covariates=["W"])
            .single()
        )
        for k, e, t in (("rr", f["rr"], M1 / B), ("ey0/ey_obs", f.ratio("ey0", "ey_obs", kind="rr"), B / O)):
            lo, hi = e.plugin_interval
            out.append((name, k, e.support.label, lo <= t <= hi))
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as p:
        d = pd.DataFrame(
            [
                x
                for z in p.map(
                    one,
                    [(nm, i) for nm in ("few", "extrap", "ref_p2") for i in range(int(sys.argv[1]))],
                    chunksize=5,
                )
                for x in z
            ],
            columns="law ratio label hit".split(),
        )
    print(d.groupby(["law", "ratio", "label"]).hit.agg(["size", "mean"]))
