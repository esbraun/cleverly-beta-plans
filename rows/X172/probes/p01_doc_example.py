"""P01: reproduce the user-guide example and its printed numbers; seed resolution; determinism."""
import warnings, numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate

frame, _ = make_linear_ate(n=200, seed=21)
before = frame.copy(deep=True)
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4")))
res = study.estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=21)
gstate = np.random.get_state()[1][:5].copy()
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    r = res.diagnostics.refute(random_state=21)
print(r.summary())
print("warnings:", [str(x.message)[:120] for x in w])
print("passed:", r.passed, "random_state:", r.random_state)
print("frame unchanged:", frame.equals(before), "global rng untouched:", np.array_equal(gstate, np.random.get_state()[1][:5]))
r2 = res.diagnostics.refute()  # inherits fit seed 21 (facade may cache)
from cleverly.validation import refute
r3 = refute(res, random_state=21)
r4 = refute(res)
vals = lambda rr: [t.values for t in rr.tests]
print("facade==fn:", vals(r)==vals(r3), "None seed==fit seed:", vals(r4)==vals(r3))
try:
    bool(r); print("bool did not raise")
except TypeError as e: print("bool raises TypeError ok")
print(r.to_frame())
print(r.draws_frame("placebo").head())
