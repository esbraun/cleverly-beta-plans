"""P07: benchmark() on a stratum value of a fit with baseline strata (TR "Second mechanisms and strata")."""
import traceback, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from _common import guide_fit
frame, _, _ = guide_fit()
df = frame.assign(S=(frame.W3 > 0).astype(int))
st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4", "S"), strata=("S",)))
fit = st.estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
print(list(fit.estimates))
print("bound on ate[S=1]:", fit.sensitivity.omitted_confounding(estimand="ate[S=1]").lower)
for est in ("ate", "ate[S=1]"):
    try:
        b = fit.sensitivity.benchmark(estimand=est, covariates=("W1",), random_state=1); print(est, "benchmark OK", b.to_dict())
    except Exception:
        traceback.print_exc(limit=-4)
print("capability row:", fit.sensitivity.capability("benchmark"))
