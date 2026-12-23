"""The plan's section 5 laws, their exact truths, and one fit (sizing pilot of X313).

  PYTHONPATH=. .venv/bin/python fresh.py OUT LAW START STOP
"""
import os, sys, pickle, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect_wide as c
import numpy as np, pandas as pd
from numpy.polynomial.hermite_e import hermegauss
from scipy.special import expit
warnings.simplefilter("ignore")
# J clusters; rows per cluster (lo, hi); propensity kind; latent SD, latent-by-arm SD; weights
LAWS = {
    "site":   dict(J=80, size=(25, 25), g="cluster", b=1.4, u=.4, ua=0.0),
    "site24": dict(J=24, size=(30, 30), g="cluster", b=0.7, u=.4, ua=0.0),
    "within14": dict(J=14, size=(10, 50), g="row", b=0.6, u=.6, ua=.8),
    "thin":   dict(J=150, size=(12, 12), g="mix", b=0.0, u=.4, ua=0.0),
    "site24k": dict(J=24, size=(30, 30), g="cluster", b=0.7, u=.4, ua=0.0, how="known"),  # diagnosis: true propensity
    "siteu":  dict(J=80, size=(25, 25), sd=.8, g="cluster", b=1.4, u=.8, ua=0.0),
    "fold15": dict(J=15, size=(30, 30), g="row", b=0.6, u=.6, ua=.8, how="fold"),
    "insample14": dict(J=14, size=(10, 50), g="row", b=0.6, u=.6, ua=.8, how="in"),
    "weights": dict(J=60, size=(20, 20), g="row", b=0.6, u=.4, ua=0.0, w=.7),
}
TAG = {n: i + 1 for i, n in enumerate(("site", "site24", "thin", "weights", "within14", "siteu", "fold15", "insample14", "site24k"))}
def draw(name, rng):
    k = LAWS[name]; J = k["J"]
    m = rng.integers(k["size"][0], k["size"][1] + 1, J)
    if "sd" in k: m = np.maximum(np.rint(25 * np.exp(k["sd"] * rng.normal(size=J) - k["sd"] ** 2 / 2)).astype(int), 5)
    cl = np.repeat(np.arange(J), m); n = cl.size
    X = rng.normal(size=J)[cl]; W = rng.normal(size=n); u = k["u"] * rng.normal(size=J)[cl]; ua = k["ua"] * rng.normal(size=J)[cl]
    if k["g"] == "cluster": A = (rng.random(J) < expit(k["b"] * X[np.unique(cl, return_index=True)[1]]))[cl].astype(int); V = X
    elif k["g"] == "row": A = (rng.random(n) < expit(k["b"] * W + .3 * X)).astype(int); V = X
    else:
        hi = np.zeros(J); hi[rng.permutation(J)[:40]] = 1; V = hi[cl]; A = (rng.random(n) < np.where(V == 1, .7, .03)).astype(int)
    Y = (rng.random(n) < expit(-.3 + .6 * A + .6 * X * (k["g"] != "mix") + .5 * W + u + ua * A)).astype(float)
    d = pd.DataFrame(dict(Y=Y, A=A, V=V, W=W, cluster=cl))
    if k.get("how") == "known": d["g1"] = expit(k["b"] * X); d["g0"] = 1 - d["g1"]
    if "w" in k:
        w = np.exp(k["w"] * rng.normal(size=J))[cl]; d["w"] = w / w.mean()
    return d
def truths(name):
    k = LAWS[name]; x, p = hermegauss(80); p = p / p.sum(); s = (k["g"] != "mix")
    def q(a, sd): return (p * expit(-.3 + .6 * a + sd * x)).sum()
    sd = lambda a: np.sqrt((.6 * s) ** 2 + .25 + k["u"] ** 2 + (a * k["ua"]) ** 2)
    e1, e0 = q(1, sd(1)), q(0, sd(0)); out = dict(ate=e1 - e0, ey1=e1, ey0=e0)
    # ATT: X and W tilt the treated rows; 2-d quadrature, the rest of the index is normal
    X, W = np.meshgrid(x, x); P = np.outer(p, p)
    if s:
        g = expit(k["b"] * X) if k["g"] == "cluster" else expit(k["b"] * W + .3 * X)
        def m(a):
            r = np.sqrt(k["u"] ** 2 + (a * k["ua"]) ** 2); return sum(pp * expit(-.3 + .6 * a + .6 * X + .5 * W + r * xx) for xx, pp in zip(x, p))
        out["att"] = float((P * g * (m(1) - m(0))).sum() / (P * g).sum())
    else: out["att"] = e1 - e0
    return out
def fit(name, d, rep):
    from cleverly.estimators import TMLE
    from cleverly.learners import GLM
    how = LAWS[name].get("how")
    kw = dict(weights="w") if "w" in d else {}
    if how == "known": kw["treatment_probabilities"] = {1.0: "g1", 0.0: "g0"}
    # GLM learners: the propensity is correctly specified on every law
    return TMLE(outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), estimands=("ate", "ey1", "ey0") if how == "fold" else ("ate", "att", "ey1", "ey0"),
        cross_fit=how != "in", cv_evaluation=how == "fold", n_folds=5, simultaneous=False, random_state=rep).fit(d, outcome="Y", treatment="A", covariates=["V", "W"], id="cluster", **kw).single()
if __name__ == "__main__":
    out, name, a, b = sys.argv[1:5]; tr = truths(name); rows, errors = [], []
    for rep in range(int(a), int(b)):
        try:
            c.PIECES.clear(); d = draw(name, np.random.default_rng([3131, TAG[name], rep + 1])); c.CODES = 2000
            r = fit(name, d, rep); codes = d["cluster"].to_numpy(); k = codes.max() + 1
            for x in c.record(r, tr, codes, np.asarray(r.data.weights, float)):
                for q in ("curve", "wmass", "w2"): x[q] = x[q][:k]
                x["arms"] = [(g, l[:k], q_[:k], R[:k]) for g, l, q_, R in x["arms"]]; x["rep"] = rep; rows.append(x)
        except Exception as error: errors.append((rep, repr(error)[:250]))
    pickle.dump(dict(rows=rows, errors=errors), open(f"{out}/fresh-{name}-{a}.pkl", "wb")); print(name, a, len(rows), len(errors), errors[:1])
