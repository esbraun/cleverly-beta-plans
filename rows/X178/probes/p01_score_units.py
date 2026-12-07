"""X178 probe 1: are the fluctuation score and its bar in the same units?

Fits the same continuous-outcome ATE with Y scaled by c in {1e-3, 1, 1e3}; a score check whose
rows are unit-consistent gives the same score/threshold ratio at every c.
"""
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
from cleverly.validation import score_check

frame, _ = make_linear_ate(n=2000, seed=3)
for c in (1e-3, 1.0, 1e3):
    f = frame.copy(); f["Y"] = f["Y"] * c
    st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
    r = st.identify(ATE()).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), random_state=0, cross_fit=False)
    sc = score_check(r)
    span = r.repeats[0].nuisance.scaler.range
    for row in sc.rows:
        print(f"c={c:g} span={span:.4g} {row.name:12s} {row.kind:16s} score={row.score:.3e} thr={row.threshold:.3e} ratio={row.score/row.threshold:.3e} init={row.score_initial:.3e}")
    fl = next(iter(r.repeats[0].fluctuations.values()))
    print("   raw fluct score vector", fl.score, "scale", fl.score_scale)
