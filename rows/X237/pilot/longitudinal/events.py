"""Pilot of a second unit for a binary target: 4 E, with E the smaller of events and non-events among the rows fitted.

A logistic regression's leverage follows v = p (1 - p), so its first-order loss is d / K with K the Kish size of v.
v <= 1/4 gives K >= 4 sum(v), and sum(v) is about E for a rare outcome. So `d <= .02 * 4 E` keeps the loss that .02 a row was chosen for.
Every group holds a narrow control (d = 3). `ratio` in the output is d / (4 E).
`haz`: held treatment, a hazard at each of four visits, rarest law of rare.py. `two`: two randomized visits, uneven risk. `point`: TMLE.
Usage: events.py OUT REPS FILTER
"""
import sys
import warnings
import zlib

import law
import routes
from law import *

from cleverly.estimators import TMLE


def truth(c, s):
    return float((W_ * expit(c["b0"] + c["sd"] * Z + .4 * s)).sum())


def one(arg):
    c, i = arg
    if c.get("surv"):
        return routes.one(arg)
    rng = np.random.default_rng([237, 20261223, 12, zlib.crc32(c["name"].encode()), i])
    n, p, K = c["n"], c["p"], c["K"]
    W = rng.normal(size=(n, p))
    A = rng.binomial(1, .5, size=(n, K))
    y = rng.binomial(1, expit(c["b0"] + c["sd"] * W.sum(1) / np.sqrt(p) + .4 * A.sum(1)))
    names = [f"W{j}" for j in range(p)]
    f = pd.DataFrame({**{w: W[:, j] for j, w in enumerate(names)}, **{f"A{t}": A[:, t] for t in range(K)}, "Y": y.astype(float)})
    prior = DummyClassifier(strategy="prior")
    r = dict(cell=c["name"], i=i, m=[n] * 2 if K == 1 else [int((A == a).all(1).sum()) for a in (1, 0)])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            if K == 1:
                res = TMLE(estimands=("ate", "ey1", "ey0"), reference=0, outcome_learner=GLM(), treatment_learner=prior, cross_fit=False, simultaneous=False, random_state=i).fit(f, outcome="Y", treatment="A0", covariates=names).single()
                ate, lev = "ate", "ey1"
            else:
                res = LTMLE({"always": (1,) * K, "never": (0,) * K}, reference="never", outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=prior, n_folds=1,
                            simultaneous=False, random_state=i).fit(f, outcome="Y", treatment=[f"A{t}" for t in range(K)], baseline=names, time_varying=[[] for _ in range(K)])
                lev, ate = "ey_regimen[always]", [k for k in res.estimates if "vs" in k][0]
            t1, t0 = truth(c, K), truth(c, 0)
            for key, nm, t in (("lev", lev, t1), ("ate", ate, t1 - t0)):
                e = res.estimates[nm]
                r[key] = [e.psi - t, e.std_error, *[b - t for b in e.ci]]
                r["row"] = f"{e.support.label}/{e.support.row}"
        except Exception as x:
            r["fail"] = f"{type(x).__name__}: {x}"[:300]
    return r


def events(c):
    """Expected events in the smallest regression an estimate reads."""
    if c.get("surv"):
        s = np.ones_like(routes.Zq)
        h = [expit(c["b0"] + .7 * routes.Zq - .4 * a) for a in (0, 1)]
        alive = [s * .95 * ((1 - x) * .95) ** 3 for x in h]
        return float(c["n"] / 2 * sum((routes.Wq * a * x).sum() for a, x in zip(alive, h)))
    if c["K"] == 1:
        return c["n"] * (truth(c, 0) + truth(c, 1)) / 2
    return c["n"] / 2 ** c["K"] * truth(c, 0)


CELLS = [dict(name=f"ev-haz-n{n}-d{p}", route="hazard", surv=1, held=1, K=4, n=n, p=p, b0=-4.5) for n, p in ((2500, 3), (2500, 6), (2500, 12), (2500, 20), (10000, 9), (10000, 40))]
CELLS += [dict(name=f"ev-two-d{p}", K=2, n=8000, p=p, b0=-5., sd=2.5) for p in (3, 11, 25, 40)]
CELLS += [dict(name=f"ev-point-n4000-b{b}-sd{s}-d{p}", K=1, n=4000, p=p, b0=b, sd=s) for b, s in ((-4.5, 1.), (-5., 2.5)) for p in (3, 40, 80)]
if __name__ == "__main__":
    law.one = one
    pick = [c for c in CELLS if sys.argv[3] in c["name"]]
    for c in pick:
        s = one((c, 0))
        e = events(c)
        print(f"{c['name']}: E={e:.0f} d/(4E)={c['p'] / (4 * e):.3f} {s.get('fail') or s.get('row') or s.get('lab')}", flush=True)
    run(pick, int(sys.argv[2]), sys.argv[1])
