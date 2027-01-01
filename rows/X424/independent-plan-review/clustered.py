"""PAF on main with and without cluster ids of four independent rows. Usage: clus.py LAW R"""

import sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
import pole, cover as c


def T(l):
    q = np.array(l["q"])
    pw = np.array(l["pw"])
    return dict(c.means(dict(l, t=0.0)), ate=(q[1] - q[0]) @ pw, ey1=q[1] @ pw)


def one(a):
    name, i = a
    l = pole.LAWS[name]
    t = c.means(dict(l, t=0.0))["paf"]
    rng = np.random.default_rng([424, 5503, list(pole.LAWS).index(name), i])
    n = l["n"]
    w = rng.choice(2, n, p=l["pw"])
    A = rng.binomial(1, np.array(l["g"])[w])
    r = rng.binomial(1, np.array(l["pi"])[A, w])
    y = np.where(r, rng.binomial(1, np.array(l["q"])[A, w]), np.nan)
    d = pd.DataFrame(dict(A=A, R=r, Y=y, W=w, Z=np.arange(n) // 4))
    out = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for kw in ({}, {"id": "Z"}):
            e = (
                c.TMLE(
                    outcome_learner=c.ix(),
                    treatment_learner=c.lr(),
                    missingness_learner=c.ix(),
                    cross_fit=False,
                    simultaneous=False,
                    random_state=1,
                    estimands=("par", "paf", "ate", "ey1"),
                )
                .fit(d, delta="R", outcome="Y", treatment="A", covariates=["W"], **kw)
                .single()
            )
            for k in ("par", "paf", "ate", "ey1"):
                lo, hi = e[k].plugin_interval
                tt = T(l)[k]
                out.append((name, k, bool(kw), e[k].support.label, lo <= tt <= hi))
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as p:
        d = pd.DataFrame(
            [
                x
                for z in p.map(
                    one,
                    [(nm, i) for nm in sys.argv[1].split(",") for i in range(int(sys.argv[2]))],
                    chunksize=5,
                )
                for x in z
            ],
            columns="law k clustered label hit".split(),
        )
    print(d.groupby(["law", "k", "clustered", "label"]).hit.agg(["size", "mean"]))
