"""X178 probe 2: nonzero witness for p01 -- an unsolved fluctuation judged against a mis-scaled bar.

One-step targeting capped at one iteration leaves the score unsolved. The fluctuation row's score
is on the [0, 1]-scaled outcome while its bar is in outcome units, so its verdict flips with the
outcome's units although the fit is the same fit.
"""
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, CrossFitting, ModelSpec, PointTreatment, Runtime, Targeting, TMLEMethod
from cleverly.datasets import make_linear_ate
from cleverly.validation import score_check

frame, _ = make_linear_ate(n=2000, seed=3)
for c in (1e-6, 1e-5, 1e-3, 1.0, 1e3, 1e5):
    f = frame.copy(); f["Y"] = f["Y"] * c
    st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
    m = TMLEMethod(models=ModelSpec(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000)),
                   cross_fitting=CrossFitting(enabled=False), runtime=Runtime(random_state=0),
                   targeting=Targeting(algorithm="one_step", max_iter=1, step_size=0.001))
    r = st.identify(ATE()).estimate(method=m)
    sc = score_check(r)
    span = r.repeats[0].nuisance.scaler.range
    for row in sc.rows:
        print(f"c={c:g} span={span:.4g} {row.name:6s} {row.kind:16s} score={row.score:.3e} thr={row.threshold:.3e} passed={row.passed}")
    # hand score of the fluctuation in outcome units: mean over rows of h_a * (Y - Q*_A)
    fl = next(iter(r.repeats[0].fluctuations.values()))
    print("   stored score", fl.score, "x span ->", fl.score * span)
