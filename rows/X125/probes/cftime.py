import time, warnings, numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import variable_importance
from cleverly.estimators import TMLE
from design_calc import laws
law = laws()["nulls_beside_signals"]
f = law.sample(2000, np.random.default_rng(1))
for cf in (False, True):
    kw = dict(n_folds=5) if cf else dict(cross_fit=False)
    est = TMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=2000), treatment_learner=LogisticRegression(C=1e6, max_iter=2000), simultaneous=False, random_state=0, **kw)
    ts = []
    for _ in range(3):
        t = time.perf_counter()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = variable_importance(f, outcome="Y", candidates=[f"X{j+1}" for j in range(10)] + ["Z"], covariates=["W"], estimator=est, keep_fits=False)
        ts.append(time.perf_counter() - t)
    print("cross_fit", cf, "per run (11 candidates) min %.3fs" % min(ts), {e.estimate.support.row for e in res.entries})
