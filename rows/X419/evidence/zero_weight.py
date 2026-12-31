"""ATT and ATC intervals when the fitted chances of the target group are all 0 (a majority-class treatment learner), against a logistic treatment model.
Outcome model logistic and right, or the mean of each arm and wrong. True ATT and ATC from 2 million rows. 400 data sets of 500 rows a line."""
import warnings, collections, numpy as np, pandas as pd
from multiprocessing import Pool
from sklearn.dummy import DummyClassifier as D
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
LR = lambda: LogisticRegression(C=1e6, max_iter=500); E = lambda z: 1/(1+np.exp(-z))
def law(r, n, share): x = r.normal(size=n); a = r.binomial(1, E(np.log(share/(1-share))+.5*x)); return x, a, r.binomial(1, E(-.8+.5*a+.8*x))
def true(name, share): x, a, _ = law(np.random.default_rng(0), 2_000_000, share); d = E(-.3+.8*x)-E(-.8+.8*x); return d[a == (name == "att")].mean()
def one(z):
    name, share, g, q, t, i = z; x, a, y = law(np.random.default_rng([412, i]), 500, share)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        kw = dict(outcome_learner=D()) if q == "wrong" else dict(outcome_learner=LR())
        f = TMLE(cross_fit=False, estimands=(name,), outcome_by_arm=True, treatment_learner=D(strategy="most_frequent") if g == "all 0" else LR(), calibrate_propensity=False, random_state=1, **kw).fit(pd.DataFrame(dict(X=x, A=a, Y=y.astype(float))), outcome="Y", treatment="A", covariates=["X"]).single()
    e = f[name]; return e.supplies_inference, e.supplies_inference and e.ci[0] <= t <= e.ci[1], e.psi-t, e.std_error, tuple(sorted({v.category.__name__+": "+str(v.message)[:110] for v in w})), str(getattr(e, "status", ""))[:200], f.nuisance.propensity.values[:, int(name == "att")].sum()
if __name__ == "__main__":
    with Pool(4) as p:
        for name, share in (("att", .2), ("atc", .8)):
            t = true(name, share)
            for g in ("all 0", "logistic"):
                for q in ("right", "wrong"):
                    o = p.map(one, [(name, share, g, q, t, i) for i in range(400)], chunksize=20); s = [v for v in o if v[0]]
                    print(f"{name} g {g:8s} outcome model {q:5s}: shown {len(s)}/400, covers {np.mean([v[1] for v in s]) if s else np.nan:.3f}, bias {np.mean([v[2] for v in o]):+.3f}, SE {np.mean([v[3] for v in o]):.3f}, spread {np.std([v[2] for v in o]):.3f}", collections.Counter(v[4] for v in o).most_common(1)[0], flush=True)
