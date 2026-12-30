"""Refutations and sensitivity sweeps of a fit whose refits can empty a fold, on both trees."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
import cleverly, traceback
from cleverly.validation.refute import refute
from cleverly.estimators import TMLE
print(cleverly.__file__)
from cleverly.learners.crossfit import random_partition
N = 300; rng = np.random.default_rng(3); a = rng.integers(2, size=N); x = rng.normal(size=N)
ls = [ix for _, ix in random_partition(N, 10, seed=0)]
wt = np.zeros(N)
for ix in ls:
    for c in (0, 1): wt[ix[a[ix] == c][:2]] = 1
for empty in (False, True):
    w = wt.copy()
    if empty: w[ls[3]] = 0
    d = pd.DataFrame({"W": x, "X": rng.normal(size=N), "A": a, "Y": 5 + x + a + rng.normal(size=N), "wt": w})
    for kw in (dict(cv_evaluation=True), dict(targeting_scheme="fold")):
        if empty and "cv_evaluation" in kw: continue
        for t in ("ate", "att"):
            try: r = TMLE(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), estimands=(t,), random_state=0, q_bounds=(-10., 30.), n_folds=10, n_jobs=1, g_bounds=(.05, .95), simultaneous=False, **kw).fit(d, outcome="Y", treatment="A", covariates=["W", "X"], weights="wt").single()
            except Exception as e: print(empty, kw, t, "FIT", type(e).__name__, str(e)[:80]); continue
            print(empty, kw, t, r.estimates[t].psi, r.estimates[t].std_error)
            s = r.sensitivity
            calls = [("refute " + k, (lambda k: lambda: refute(r, estimand=t, tests=[k], n_replicates=6))(k)) for k in ("subset", "bootstrap_measurement_error", "bootstrap_stability", "placebo", "random_common_cause")]
            calls += [(f"{n} {k}", getattr(o, k)) for n, o in (("sens", s), ("diag", r.diagnostics)) for k in (('omitted_confounding',) if n == 'sens' else ('influence',)) if hasattr(o, k)]
            for tag, f in calls:
                try: o = f(); print("   ", tag, "|", " ".join(str(o).split())[:0] + repr(getattr(o, "to_frame", lambda: "")().to_dict() if hasattr(o, "to_frame") else o)[:260])
                except Exception as e: print("   ", tag, "| RAISES", type(e).__name__, str(e)[:140], [f"{f.name}:{f.lineno}" for f in traceback.extract_tb(e.__traceback__)][-5:] if isinstance(e, ZeroDivisionError) else "")
