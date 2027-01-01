"""X419 review, finding 1. Majority-class treatment learner, by target and by which arm is the majority.
300 data sets of 500 rows, one confounder, outcome model wrong (arm means). Truth by quadrature."""
import warnings, numpy as np, pandas as pd
from multiprocessing import Pool
from sklearn.dummy import DummyClassifier as D
from sklearn.linear_model import LogisticRegression as L
from cleverly.estimators import TMLE
E = lambda z: 1/(1+np.exp(-z))
NAMES = ("att", "atc", "ate")
def truth(share):
    x, b = np.polynomial.hermite.hermgauss(64); x = x*np.sqrt(2)
    p = E(np.log(share/(1-share))+.5*x); d = E(-.3+.8*x)-E(-.8+.8*x)
    return [np.average(d, weights=b*v) for v in (p, 1-p, np.ones_like(p))]
def one(z):
    share, kind, i = z; r = np.random.default_rng([419, i]); n = 500
    x = r.normal(size=n); a = r.binomial(1, E(np.log(share/(1-share))+.5*x)); y = r.binomial(1, E(-.8+.5*a+.8*x))
    g = {"majority": D(strategy="most_frequent"), "constant share": D(strategy="prior"), "logistic": L(C=1e6)}[kind]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        f = TMLE(cross_fit=False, estimands=NAMES, outcome_by_arm=True, outcome_learner=D(), treatment_learner=g,
                 random_state=1).fit(pd.DataFrame(dict(X=x, A=a, Y=y.astype(float))), outcome="Y", treatment="A", covariates=["X"]).single()
    m = f.nuisance.propensity.values.max(axis=0) == 0
    pos = any(v.category.__name__ == "PositivityWarning" for v in w)
    # plan's rule: group arm zero
    return [(f[k].psi, *f[k].ci) for k in NAMES], (m[1], m[0]), pos
if __name__ == "__main__":
    with Pool(4) as p:
        for share in (.2, .8):
            t = truth(share)
            for kind in ("majority", "constant share", "logistic"):
                o = p.map(one, [(share, kind, i) for i in range(300)], chunksize=10)
                for j, k in enumerate(NAMES):
                    v = np.array([q[0][j] for q in o])
                    rule = np.mean([q[1][j] for q in o]) if j < 2 else 0
                    print(f"treated share {share} {kind:14s} {k}: covers {np.mean((v[:,1]<=t[j])&(t[j]<=v[:,2])):.3f} bias {np.mean(v[:,0])-t[j]:+.3f}"
                          f"  plan warns {rule:.2f}  general warning {np.mean([q[2] for q in o]):.2f}", flush=True)
