"""X419 second reading: rev 2's rule on axes its own probes leave out."""
import sys, runpy, warnings, numpy as np, pandas as pd
sys.path[:0] = [sys.argv[1]]; import rev2
from rev2 import TMLE, original, env, prefix
from sklearn.dummy import DummyClassifier as D
from cleverly.estimators import AdaptiveIPTW
r = np.random.default_rng(5); n = 300; x = r.normal(size=n); a = (r.random(n) < .2)*1.; y = r.binomial(1, .5, n)*1.
d = pd.DataFrame(dict(X=x, A=a, Y=y)); d3 = d.assign(A=np.where(r.random(n) < .1, "c", np.where(a > 0, "b", "a")))
dm = d.assign(R=0., Y=np.where(r.random(n) < .1, np.nan, y)); da = d.assign(A=np.where(r.random(n) < .1, np.nan, a))
dm["R"] = dm.Y.notna()*1.; da["R"] = da.A.notna()*1.
dc = d.assign(A=x*.5 + r.normal(size=n)); G = D(strategy="most_frequent")
def go(tag, cls, frame, fit={}, **k):
    out = []
    for m in (original, env["_fit_single"]):
        TMLE._fit_single = m
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            try: f = cls(outcome_learner=D(), random_state=1, n_folds=5, **k).fit(frame, treatment="A", outcome="Y", covariates=["X"], **fit).single()
            except Exception as e: print(tag, type(e).__name__, str(e)[:160]); return
        out.append(str({q: (v.psi, v.supplies_inference and v.ci) for q, v in f.estimates.items()}))
    print(tag, "same", out[0] == out[1], [str(v.message)[len(prefix):] for v in w if prefix in str(v.message)])
go("three arms", TMLE, d3, treatment_learner=G, estimands=("att", "atc"))
go("missing Y", TMLE, dm, dict(delta="R"), treatment_learner=G, estimands=("ate",))
go("missing A", TMLE, da, dict(treatment_delta="R"), treatment_learner=G, estimands=("ate",))
go("adaptive iptw", AdaptiveIPTW, d, treatment_learner=G, estimands=("ate",))
from cleverly.estimators import CTMLE, DRTMLE
go("ctmle", CTMLE, d, treatment_learner=G, estimands=("ate",))
from sklearn.linear_model import LinearRegression as LR
f = CTMLE(outcome_learner=D(), treatment_learner=G, estimands=("ate",), random_state=1, n_folds=5).fit(d, treatment="A", outcome="Y", covariates=["X"]).single(); print("ctmle max per arm", f.nuisance.propensity.values.max(axis=0))
go("drtmle", DRTMLE, d, treatment_learner=G, estimands=("ate",), reduced_outcome_learner=LR(), reduced_treatment_learner=LR())
go("fold updates", TMLE, d, treatment_learner=G, estimands=("ate",), targeting_scheme="fold")
go("natural course", TMLE, dm, dict(delta="R"), estimands=("ey",))
from cleverly.interventions import Shift
go("continuous shift", TMLE, dc, interventions=[Shift(.1, cap=None)] )
