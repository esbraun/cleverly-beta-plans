import sys, time, hashlib, pickle, warnings
sys.path.insert(0, "/tmp/claude-0/g4")
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.estimators import TMLE
from cleverly import sensitivity as sens
arm, n, jobs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); assert cleverly.__file__.startswith(arm)
rng = np.random.default_rng(4715)
w = rng.normal(size=(n, 2)); a = rng.binomial(1, expit(0.3*w[:,0]-0.2*w[:,1]))
y = 0.4*a + 0.3*w[:,0] + rng.normal(size=n)
f = pd.DataFrame(dict(Y=y, A=a, W0=w[:,0], W1=w[:,1], sw=rng.uniform(0.5, 2, n)))
d = rng.binomial(1, expit(1.0+0.2*w[:,1])); fm = f.copy(); fm.loc[d==0,"Y"]=np.nan; fm["delta"]=d
def frame_digest(fr):
    fr = fr.to_pandas() if hasattr(fr, "to_pandas") else fr
    return hashlib.sha256(pickle.dumps({c: (np.asarray(fr[c]).tobytes() if np.asarray(fr[c]).dtype != object else list(fr[c])) for c in fr.columns})).hexdigest()[:16]
def est(**kw):
    return TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=200), n_folds=5, simultaneous=False, random_state=4715, n_jobs=jobs, **kw)
cases = {
 "plain": lambda: est(cross_fit=False).fit(f, outcome="Y", treatment="A", covariates=["W0","W1"]).single(),
 "weighted-cf": lambda: est(cross_fit=False).fit(f, outcome="Y", treatment="A", covariates=["W0","W1"], weights="sw").single(),
 "missing": lambda: est(cross_fit=False, missingness_learner=LogisticRegression(max_iter=200)).fit(fm, outcome="Y", treatment="A", covariates=["W0","W1"], delta="delta").single(),
}
for name, mk in cases.items():
    r = mk()
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        t = time.perf_counter(); b = sens.marginal_sensitivity_bounds(r, gamma=(1.0, 1.5, 2.0)); dt = time.perf_counter()-t
    extra = ""
    if name == "plain":
        b2 = sens.marginal_sensitivity_bounds(r, gamma=(1.5,), estimand="ey1"); extra = frame_digest(b2.to_frame())
    print(name, f"{dt:.2f}s", frame_digest(b.to_frame()), extra, sorted({str(x.message)[:60] for x in wl}), flush=True)
