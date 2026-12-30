"""Every reading of a bootstrap that lost all, or nearly all, of its refits to a weightless fold."""
import warnings; warnings.simplefilter("ignore")
import tempfile, os
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
import cleverly
from cleverly.estimators import TMLE
rng = np.random.default_rng(42); N = 300
x = rng.normal(size=N); a = rng.integers(2, size=N)
d = pd.DataFrame({"W": x, "A": a, "Y": 5 + x + a + rng.normal(size=N), "wt": 0.0})
def go(d, **k):
    o = dict(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), random_state=0, q_bounds=(0., 20.), n_folds=10, n_jobs=1, g_bounds=(.05, .95), cv_evaluation=True); o.update(k)
    return TMLE(**o).fit(d, outcome="Y", treatment="A", covariates=["W"], weights="wt").single()
def say(tag, f):
    try: print("  ", tag, "|", str(f()).replace("\n", " ")[:330])
    except Exception as e: print("  ", tag, "| RAISES", type(e).__name__, str(e)[:250])
from cleverly.learners.crossfit import random_partition
folds = [ix for _, ix in random_partition(N, 10, seed=0)]
rows12 = [6, 12, 62, 76, 88, 94, 96, 182, 197, 215, 243, 258]
rows20 = [i for ix in folds for i in list(ix[a[ix] == 1][:1]) + list(ix[a[ix] == 0][:1])]
for label, rows, est, kw in (("ey_obs", rows12, ("ey_obs",), {}), ("ate", rows20, ("ate", "ey1", "ey0"), {}), ("ate fold", rows20, ("ate", "ey1", "ey0"), dict(targeting_scheme="fold")), ("ate rep", rows20, ("ate", "ey1", "ey0"), dict(repeats=1))):
    e = d.copy(); e.loc[rows, "wt"] = 1.
    for interval in ("percentile",):
        for sim in (False, True):
            print(label, interval, "simultaneous", sim)
            try: r = go(e, estimands=est, n_bootstrap=6, simultaneous=sim, **kw)
            except Exception as x: print("   FIT RAISES", type(x).__name__, str(x)[:300]); continue
            p = go(e, estimands=est, simultaneous=sim, **kw)
            b = r.bootstrap; n = est[0]
            print("   equal to the plain fit:", [(r.estimates[k].psi, r.estimates[k].ci) == (p.estimates[k].psi, p.estimates[k].ci) for k in est], "failed", b.n_failed, "weightless", b.n_weightless, "draws", b.draws[n].size)
            for tag, f in (("reason", lambda: b.withheld_reason), ("band", lambda: getattr(r, "bootstrap_band", "none")), ("interval", lambda: r.estimates[n].bootstrap.ci), ("support", lambda: r.estimates[n].bootstrap.support.reason), ("est summary", lambda: len(str(r.estimates[n].summary()))), ("summary", lambda: str(b.summary())), ("full", lambda: len(str(b.summary(detail="full"))) + len(str(r.summary()))), ("frame", b.to_frame), ("result frame", lambda: len(r.to_frame())), ("plot", lambda: type(b.plot())), ("load", lambda: (r.save(os.path.join(tempfile.mkdtemp(), "f.joblib")), 1)[1])): say(tag, f)
