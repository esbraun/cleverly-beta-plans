"""How often the rule replaces the few-rows warning: python lost_warning.py REPS [stacked]   (run on the prototype; without its change to _summary/_estimates.py it shows the rule of the plan)

In-sample logit model at 30 clusters of 40 rows, or stacked at 15. A coefficient "has the note" when the support reason still names the sparse rows or arm.
The base status is read from the same fit with the scope of the model unread.
"""
import sys, warnings; warnings.simplefilter("ignore")
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, hard
from hard import *
import importlib; T = importlib.import_module("cleverly.estimators.tmle")
STACKED = "stacked" in sys.argv; FIT = dict(cross_fit=True, n_folds=5) if STACKED else dict(cross_fit=False)
real = T.point_model_scope
def one(a):
    level, w, s = a; warnings.simplefilter("ignore"); out = []
    for scoped in (False, True):
        T.point_model_scope = real if scoped else (lambda n, d: T.PointModelScope.unread())
        kw = dict(weights=h, weights_kind="known") if w else {}
        d = hard.make(np.random.default_rng([339, s]), 15 if STACKED else 30, level)
        f = TMLE(outcome_learner=GLM(), treatment_learner=GLM(), estimands=None, **FIT, simultaneous=False, random_state=1, msm=MSM(design=X, terms=("1", "a", "V", "aV"), design_kind="known", link="logit", **kw)).fit(d, outcome="Y", treatment="A", covariates=["W", "V"], id="id").single()
        t = f.summary(); t = " ".join((t if isinstance(t, str) else str(t)).split())
        out.append((f.estimates["msm[V]"].inference, "Few rows decide" in t, f.estimates["msm[V]"].support.reason))
    return out
if __name__ == "__main__":
    for level, w in (("logn", False), ("row", True), ("row", False)):
        with ProcessPoolExecutor(3) as x: r = list(x.map(one, [(level, w, s) for s in range(int(sys.argv[1]))]))
        print(level, "weights exp(W)" if w else "equal weights", "| base -> rule:", pd.Series([a[0] + " -> " + b[0] for a, b in r]).value_counts().to_dict(), "| summary says few rows decide: base", np.mean([a[1] for a, b in r]), "rule", np.mean([b[1] for a, b in r]))
        q = [(a, b) for a, b in r if a[0] == "sparse_arm_plugin"][:1]
        for a, b in q: print("   base reason:", a[2][:260], "\n   rule reason:", b[2][:700])
