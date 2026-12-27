import sys, warnings, time, copy, pickle
warnings.simplefilter("ignore"); sys.path.insert(0, sys.argv[1])
import numpy as np
from sklearn.base import BaseEstimator, clone
from sklearn.frozen import FrozenEstimator
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from sklearn.model_selection import GridSearchCV, KFold
from cleverly.estimators import TMLE
from cleverly.interventions import *
from cleverly.datasets import make_linear_ate
from cleverly.learners import SuperLearner
f, _ = make_linear_ate(n=600, seed=3); W = ["W1", "W2", "W3", "W4"]
def fit(o, t=None, **k):
    e = TMLE(estimands=("ate",), outcome_learner=o, treatment_learner=t or LogisticRegression(), random_state=0, q_bounds=(-20., 20.), **k)
    return e, e.fit(f, outcome="Y", treatment="A", covariates=W).single()
def tryit(tag, g):
    try: print(f"{tag:46s}", g())
    except Exception as x: print(f"{tag:46s}", type(x).__name__, str(x)[:110])
class NoClone(Ridge):
    def __init__(self, a=1, **kw): super().__init__(); self.kw = kw
    def get_params(self, deep=True): raise RuntimeError("no params")
tryit("unclonable, used", lambda: round(fit(NoClone())[1]["ate"].psi, 5))
tryit("unclonable, unused (missingness)", lambda: round(fit(Ridge(), missingness_learner=NoClone())[1]["ate"].psi, 5))
rs = np.random.RandomState(1); rf = RandomForestRegressor(20, random_state=rs)
def rst():
    e, r = fit(rf); a = r["ate"].psi; b = r.estimator.refit(r.data)["ate"].psi; rs.random_sample(5); c = r.estimator.refit(r.data)["ate"].psi; return a == b, a == c
tryit("RandomState: refit repeats, and after it advances", rst)
pre = FrozenEstimator(LinearRegression().fit(f[W].assign(A=f.A), f.Y))
tryit("frozen prefit learner is shared", lambda: fit(pre)[1].estimator.outcome_learner is pre)
tryit("grid search, KFold(RandomState)", lambda: round(fit(GridSearchCV(Ridge(), {"alpha": [1., 9.]}, cv=KFold(3, shuffle=True, random_state=np.random.RandomState(2))))[1]["ate"].psi, 6))
o = Ridge(); e, r = fit(o, o if False else None)
tryit("save and load refit", lambda: (o.set_params(alpha=1e5), pickle.loads(pickle.dumps(r)).estimator.refit(r.data)["ate"].psi == r["ate"].psi)[1])
try:
    from cleverly.learners._settled import settled
    for tag, l in (("ridge", Ridge()), ("default library SuperLearner", None), ("SuperLearner of 4", SuperLearner([("a", Ridge()), ("b", LinearRegression()), ("c", RandomForestRegressor()), ("d", GridSearchCV(Ridge(), {"alpha": [1, 2]}))]))):
        e = TMLE(estimands=("ate",), outcome_learner=l, treatment_learner=LogisticRegression())
        t = time.perf_counter(); [settled(e) for _ in range(200)]; print("copy of settings,", tag, f"{(time.perf_counter()-t)*5:.3f} ms")
except ImportError: pass
