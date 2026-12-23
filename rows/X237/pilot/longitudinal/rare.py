"""Does the .02 limit hold for a rare outcome? Same ratio of columns to rows, falling share of events.

`point`: one randomized node, n = 4,000, 40 columns, so .02 column per row of each arm. `two`: two nodes, n = 8,000, 40 columns, 2,000 followers.
`haz`: a held treatment and a hazard regression at each of four visits, 40 columns on about 2,000 rows at risk.
The intercept sets the share of events. Truth by quadrature over the normal index.
"""
import sys
import warnings
import zlib

import law
import routes
from law import *

PROBS = {}


def truth(b0, s):
    return float((W_ * expit(b0 + Z + .4 * s)).sum())


def simple(arg):
    c, i = arg
    if c.get("surv"):
        return routes.one(arg)
    rng = np.random.default_rng([237, 20261223, 11, zlib.crc32(c["name"].encode()), i])
    n, p, K = c["n"], c["p"], c["K"]
    W = rng.normal(size=(n, p))
    A = rng.binomial(1, .5, size=(n, K))
    y = rng.binomial(1, expit(c["b0"] + W.sum(1) / np.sqrt(p) + .4 * A.sum(1)))
    f = pd.DataFrame({**{f"W{j}": W[:, j] for j in range(p)}, **{f"A{t}": A[:, t] for t in range(K)}, "Y": y.astype(float)})
    one_ = (A == 1).all(1)
    r = dict(cell=c["name"], i=i, m=[int((A == a).all(1).sum()) for a in (1, 0)], ev=int(y[one_].sum()))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            prior = DummyClassifier(strategy="prior")
            res = LTMLE({"always": (1,) * K, "never": (0,) * K}, reference="never", outcome_learner=GLM(), pseudo_learner=GLM(),
                        treatment_learner=prior, n_folds=1, simultaneous=False, random_state=i).fit(
                f, outcome="Y", treatment=[f"A{t}" for t in range(K)], baseline=[f"W{j}" for j in range(p)], time_varying=[[] for _ in range(K)])
            t1, t0 = truth(c["b0"], K), truth(c["b0"], 0)
            ate = [k for k in res.estimates if "vs" in k][0]
            for key, nm, t in (("lev", "ey_regimen[always]", t1), ("ate", ate, t1 - t0)):
                e = res.estimates[nm]
                r[key] = [e.psi - t, e.std_error, *[b - t for b in e.ci]]
                r["row"] = f"{e.support.label}/{e.support.row}"
        except Exception as x:
            r["fail"] = f"{type(x).__name__}: {x}"[:300]
    return r


CELLS = [dict(name=f"rare-point-b{b}", K=1, n=4000, p=40, b0=b) for b in (-.5, -2.5, -3.5, -4.5)]
CELLS += [dict(name=f"rare-two-b{b}", K=2, n=8000, p=40, b0=b) for b in (-3.5, -4.5)]
CELLS += [dict(name=f"rare-haz-b{b}", route="hazard", surv=1, held=1, K=4, n=n, p=40, b0=b) for b, n in ((-2., 3500), (-3.5, 2600), (-4.5, 2500))]
# Is a low contrast ratio at the rarest hazard due to width or to the few events? The same law at 3 columns, and at 40 with more draws.
CELLS += [dict(name=f"more-rarest-d{p}", route="hazard", surv=1, held=1, K=4, n=2500, p=p, b0=-4.5) for p in (3, 40)]
if __name__ == "__main__":
    law.one = simple
    pick = [c for c in CELLS if len(sys.argv) < 4 or sys.argv[3] in c["name"]]
    for c in pick:
        s = simple((c, 0))
        print(c["name"], "events among treated followers:", s.get("ev"), s.get("fail"), s.get("row"), flush=True)
    run(pick, int(sys.argv[2]), sys.argv[1])
