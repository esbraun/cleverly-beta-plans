"""Reviewer's checks for X436's plan: an arm held only by rows of weight 0, and the count-only factor."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.inference.cluster import influence_variance
warnings.simplefilter("ignore")
lr = LogisticRegression(C=np.inf, tol=1e-10, max_iter=2000)
def fit(x, **f):
    k = dict(cross_fit=False); k.update(f.pop("kw", {}))
    return TMLE(simultaneous=False, treatment_learner=lr, outcome_learner=lr, random_state=1, **k).fit(
        x, treatment="A", outcome="Y", weights="wt", covariates=["W"], **f).single()
for seed in range(5):
    r = np.random.default_rng(seed); n = 400
    W = r.normal(size=n); A = r.integers(0, 3, n)
    Y = np.where(A == 2, r.binomial(1, .95, n), r.binomial(1, 1 / (1 + np.exp(-W))))
    d = pd.DataFrame(dict(A=A, W=W, Y=Y, wt=np.where(A == 2, 0., 1.), g=np.arange(n) % 40))
    for name, kw in (("in sample", {}), ("five folds", dict(cross_fit=True, n_folds=5))):
        try:
            z = fit(d, kw=kw); e = z.estimates["ey[2.0]"]
            print(seed, name, "ey[2]", round(e.psi, 3), np.round(e.ci, 3), e.inference, "true .95")
        except Exception as err: print(seed, name, type(err).__name__, str(err)[:160])
# the factor from a count alone
x = d.copy(); x["A"] = (x.A == 1).astype(int); x["wt"] = np.where(np.arange(n) % 4 == 0, 0., r.uniform(.5, 2, n))
a, b = fit(x), fit(x[x.wt > 0]); m = int((x.wt > 0).sum())
for k in a.estimates:
    u = np.asarray(a.estimates[k].influence_curve) / n; v = np.asarray(b.estimates[k].influence_curve)
    count = m / (m - 1) * (np.sum(u**2) - np.sum(u)**2 / m)
    print(k, "now/deleted", influence_variance(u * n)**.5 / influence_variance(v)**.5, "count only/deleted", count**.5 / influence_variance(v)**.5)
