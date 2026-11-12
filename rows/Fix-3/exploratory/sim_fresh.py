"""Rev 2 exploratory: two laws not used to choose the rule (review finding 7).

Usage (from cleverly-tmle, PYTHONPATH=.:<this directory>): python sim_fresh.py <law> <n> <R> <out.parquet>
  lognormal  continuous outcome with a lognormal error (skewness 6.2 at s = 1.2) in a stratum of
             P(V = 2) = 0.10; linear outcome model (correct), logistic treatment model (correct).
  lognormal06  as lognormal with s = 0.6 (error skewness 2.0).
  student    as lognormal with a symmetric Student t error on 3 df (scale 1), no skewness.
  rare       binary outcome near the lower bound in a stratum of P(V = 2) = 0.15, a continuous
             covariate; logistic models (correct).
Seeds 880000 + r, disjoint from rev 1's. Records est, se, truth, the curve's kurtosis over the
carrying rows, the carrying-row count, and the estimate's bounds.
"""
import sys, warnings, numpy as np, pandas as pd
from joblib import Parallel, delayed
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

S_LOG = 1.2
NAMES = ["ey[1][V=2]", "ey[0][V=2]", "ate[V=2]"]

def draw(law, n, seed):
    rng = np.random.default_rng(seed)
    if law in ("lognormal", "lognormal06", "student"):
        V = rng.choice(3, n, p=[0.6, 0.3, 0.1]); W = rng.normal(size=n)
        A = rng.binomial(1, expit(-0.2 + 0.6 * W - 0.3 * V))
        if law == "student":
            err = rng.standard_t(3, n)
        else:
            err = np.exp(rng.normal(0, S_LOG if law == "lognormal" else 0.6, n))
        Y = 1.0 + 1.0 * A + 0.5 * W + 0.3 * V + err
    else:
        V = rng.choice(3, n, p=[0.55, 0.30, 0.15]); W = rng.normal(size=n)
        A = rng.binomial(1, expit(0.1 + 0.5 * W - 0.2 * V))
        Y = rng.binomial(1, expit(-2.2 - 0.8 * A + 0.7 * W - 0.4 * V))
    return pd.DataFrame(dict(V=V, W=W, A=A, Y=Y))

def truth(law):
    if law in ("lognormal", "lognormal06", "student"):
        s = {"lognormal": S_LOG, "lognormal06": 0.6}.get(law)
        base = 1.0 + 0.3 * 2 + (np.exp(s ** 2 / 2) if s else 0.0)   # E[W] = 0 in every stratum
        return {"ey[1][V=2]": base + 1.0, "ey[0][V=2]": base, "ate[V=2]": 1.0}
    w = np.random.default_rng(1).normal(size=4_000_000)
    e1 = expit(-2.2 - 0.8 + 0.7 * w - 0.8).mean(); e0 = expit(-2.2 + 0.7 * w - 0.8).mean()
    return {"ey[1][V=2]": e1, "ey[0][V=2]": e0, "ate[V=2]": e1 - e0}

def one(law, n, seed, tr):
    warnings.filterwarnings("ignore")
    from cleverly.estimators import TMLE
    f = draw(law, n, seed)
    q = LogisticRegression(C=1e6, max_iter=2000) if law == "rare" else LinearRegression()
    r = TMLE(outcome_learner=q, treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
             cross_fit=False, estimands=("ey", "ate"), simultaneous=False, g_bounds=(0.01, 0.99),
             max_iter=100, tol=1e-10, random_state=0).fit(
        f, outcome="Y", treatment="A", covariates=["W", "V"], strata=["V"]).single()
    out = []
    for nm in NAMES:
        e = r[nm]; d = np.asarray(e.influence_curve, float); rows = d != 0
        u = d[rows] - d[rows].mean(); m = int(rows.sum())
        kap = m * np.sum(u ** 4) / np.sum(u ** 2) ** 2
        b = e.bounds if e.bounds is not None else (np.nan, np.nan)
        out.append(dict(seed=seed, name=nm, est=e.psi, se=e.std_error, truth=tr[nm], kappa_m=kap,
                        m=m, lo=b[0], hi=b[1]))
    return out

if __name__ == "__main__":
    law, n, R, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    import sim_fresh  # workers import the module by name, so PYTHONPATH carries this directory
    tr = {k: float(v) for k, v in truth(law).items()}
    res = Parallel(n_jobs=4)(delayed(sim_fresh.one)(law, n, 880000 + s, tr) for s in range(R))
    pd.DataFrame([x for r in res for x in r]).to_parquet(path)
    print("done", law, n, R, tr)
