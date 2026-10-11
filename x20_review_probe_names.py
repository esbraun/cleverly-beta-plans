"""Probe: registered-name rule of TMLEResult.ratio against the fit's registered rr."""

import warnings

from sklearn.linear_model import LogisticRegression

from cleverly.datasets import make_binary_outcome, make_multi_arm
from cleverly.estimators import TMLE

frame, _ = make_binary_outcome(n=300, seed=0)
for reference in (None, 1):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = (
            TMLE(
                outcome_learner=LogisticRegression(max_iter=1000),
                treatment_learner=LogisticRegression(max_iter=1000),
                cross_fit=False,
                estimands=("ey", "ey1", "ey0", "rr", "or"),
                reference=reference,
                simultaneous=False,
            )
            .fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"])
            .single()
        )
    print("reference", reference, "names", list(r.estimates))
    rr = r["rr"]
    for num, den in (("ey1", "ey0"), ("ey0", "ey1"), ("ey[1]", "ey[0]"), ("ey[0]", "ey[1]")):
        if num in r.estimates and den in r.estimates:
            d = r.ratio(num, den)
            print(f"  ratio({num},{den}) -> {d.name} psi={d.psi:.6f}  registered rr psi={rr.psi:.6f}")

frame, _ = make_multi_arm(n=600, seed=2, family="binomial")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = (
        TMLE(
            outcome_learner=LogisticRegression(max_iter=1000),
            treatment_learner=LogisticRegression(max_iter=1000),
            cross_fit=False,
            estimands=("ey", "rr"),
            simultaneous=False,
        )
        .fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"])
        .single()
    )
print("multi names", list(r.estimates))
levels = [n for n in r.estimates if n.startswith("ey[")]
for a in levels:
    for b in levels:
        if a != b:
            d = r.ratio(a, b)
            reg = r.estimates.get(d.name)
            print(f"  ratio({a},{b}) -> {d.name} psi={d.psi:.6f} registered={None if reg is None else round(reg.psi, 6)}")
