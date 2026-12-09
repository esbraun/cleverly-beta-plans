import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
from sklearn.linear_model import LinearRegression
from cleverly import CausalStudy, PointTreatment, ATE
f, _ = make_longitudinal(n=2000, seed=3)
f = f[f.C1 == 1].copy(); f["A"] = (f.W1 > 0).astype(float); f["Yb"] = f["L2"].gt(0).astype(float)
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    st = CausalStudy(f, design=PointTreatment(outcome="Yb", treatment="A", adjustment=("W1", "W2")))
    r = st.identify(ATE(reference=0)).estimate(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False)
print("point", r["ate"].psi, r["ate"].support.label, [ (type(x.message).__name__, str(x.message)[:150]) for x in w])
# one-node LTMLE on the same
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    rl = LTMLE({"t": 1, "c": 0}, reference="c", n_folds=1, outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
               treatment_learner=LogisticRegression(max_iter=1000)).fit(f, outcome="Yb", treatment=["A"], baseline=["W1","W2"])
print("ltmle 1 node", {k:(round(rl[k].psi,4), rl[k].support.label) for k in rl}, [ (type(x.message).__name__, str(x.message)[:150]) for x in w])
