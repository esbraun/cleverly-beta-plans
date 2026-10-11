import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE, DRTMLE
from tests.unit.test_composite_missing_data import _gaussian_frame
f = _gaussian_frame(2)
f["S"] = (f["W"] > 0).astype(int)
L = dict(outcome_learner=LogisticRegression(max_iter=2000), treatment_learner=LogisticRegression(max_iter=2000),
         missingness_learner=LogisticRegression(max_iter=2000), cross_fit=False, simultaneous=False)
def go(label, est, **kw):
    try:
        r = est.fit(f, outcome="Y", treatment="A", covariates=["W"], delta="Delta", treatment_delta="DeltaA", **kw).single()
        print(label, "OK", r.extra.get("missing_data"), list(r.estimates))
        return r
    except Exception as e:
        print(label, type(e).__name__, str(e)[:300])
go("TMLE default", TMLE(**L))
go("TMLE all", TMLE(estimands="all", **L))
go("TMLE strata", TMLE(estimands=("ate",), **L), strata=["S"])
go("DRTMLE default", DRTMLE(**L))
go("DRTMLE all", DRTMLE(estimands="all", **L))
go("DRTMLE guard=() all", DRTMLE(guard=(), estimands="all", **L))
go("TMLE screen", TMLE(estimands=("ate",), screen_treatment=True, **L))
r = go("TMLE ate", TMLE(estimands=("ate","ey0","ey1"), **L))
from cleverly.sensitivity import missingness_tilt
try:
    print(missingness_tilt(r, gamma=[0.0, 0.5]).head())
except Exception as e: print("tilt", type(e).__name__, str(e)[:200])
try:
    print(r.summary()[:600] if isinstance(r.summary(), str) else r.summary())
except Exception as e: print("summary", type(e).__name__, str(e)[:200])
from cleverly.validation import refute
try:
    out = refute(r, tests=["placebo"], n_replicates=3)
    print(out)
except Exception as e: print("refute", type(e).__name__, str(e)[:300])
# DRTMLE observational delta only, att explicit
g = f.assign(A=np.where(f["DeltaA"]==1, f["A"], 0.0))
try:
    DRTMLE(estimands=("att",), **L).fit(g, outcome="Y", treatment="A", covariates=["W"], delta="Delta")
except Exception as e: print("DRTMLE att delta-only", type(e).__name__, str(e)[:200])
try:
    r2 = TMLE(estimands=("att",), **L).fit(g, outcome="Y", treatment="A", covariates=["W"], delta="Delta").single()
    print("TMLE att delta-only", r2.extra["missing_data"], r2.estimates["att"].psi)
except Exception as e: print("TMLE att delta-only", type(e).__name__, str(e)[:200])
