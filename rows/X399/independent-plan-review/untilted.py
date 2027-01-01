"""The fit's own PAR and PAF (no tilt) at the laws of cover.py.

Usage: [REPAIR=1] python untilted.py LAW[,LAW] R. REPAIR adds the exact movement of the ratio.
"""

import os, sys, warnings, numpy as np, pandas as pd
import cover as h, fix
from dataclasses import replace
from unittest.mock import patch
from cleverly.inference import _hidden as H
from concurrent.futures import ProcessPoolExecutor


def one(a):
    name, i = a
    l = dict(h.L[name])
    l["t"] = 0.0
    tr = h.means(l)
    rng = np.random.default_rng([399, 77002, h.SEED[name], i])
    n = l["n"]
    q, pi = np.array(l["q"]), np.array(l["pi"])
    w = rng.choice(len(l["pw"]), n, p=l["pw"])
    A = rng.binomial(1, np.array(l["g"])[w])
    r = rng.binomial(1, pi[A, w])
    y = np.where(r, rng.binomial(1, q[A, w]), np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = (
            h.TMLE(
                outcome_learner=h.ix(),
                treatment_learner=h.lr(),
                missingness_learner=h.ix(),
                cross_fit=False,
                simultaneous=False,
                random_state=i,
                estimands=("par", "paf"),
            )
            .fit(
                pd.DataFrame(dict(A=A, R=r, Y=y, W=w)),
                delta="R",
                outcome="Y",
                treatment="A",
                covariates=["W"],
            )
            .single()
        )
    o = []
    for t in ("par", "paf"):
        e = f[t]
        lo, hi = e.plugin_interval
        o.append(
            (
                name,
                t,
                tr[t],
                e.support.label,
                str(e.inference),
                lo <= tr[t] <= hi,
                lo > tr[t],
                hi < tr[t],
            )
        )
    return o


def rule(arm, nat, alpha, sl):
    if nat.tilt is None and not np.ndim(sl[0]):
        g = nat.chances[0]
        nat = replace(nat, tilt=np.zeros(g.shape[1]), kappa=np.ones_like(g))
    return fix.ratio_variance(arm, nat, alpha, sl)


def run(a):
    if not os.environ.get("REPAIR"):
        return one(a)
    with patch.object(H, "observed_variance", rule):
        return one(a)


if __name__ == "__main__":
    for nm in sys.argv[1].split(","):
        with ProcessPoolExecutor(4) as p:
            d = pd.DataFrame(
                [r for z in p.map(run, [(nm, i) for i in range(int(sys.argv[2]))], chunksize=10) for r in z],
                columns="law t truth label inf cov above below".split(),
            )
        print(
            d.groupby(["law", "t", "label", "inf"])
            .agg(
                n=("cov", "size"),
                cov=("cov", "mean"),
                above=("above", "mean"),
                below=("below", "mean"),
                truth=("truth", "first"),
            )
            .to_string(header=True),
            flush=True,
        )
