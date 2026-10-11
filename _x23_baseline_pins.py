"""X23 baseline: float.hex pins for the route-stamp tests, taken on the unmodified tree."""

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.datasets import make_missing_outcome
from cleverly.estimators import DRTMLE, TMLE

assert "beta-x23" in cleverly.__file__, cleverly.__file__

frame, _ = make_missing_outcome(n=400, seed=4)
covs = [c for c in frame.columns if c.startswith("W")]


def kw(**extra):
    base = dict(
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        missingness_learner=LogisticRegression(max_iter=1000),
        cross_fit=False,
        simultaneous=False,
        random_state=0,
        estimands=["ey0", "ey1", "ate"],
    )
    base.update(extra)
    return base


def show(label, result):
    single = result.single() if hasattr(result, "single") else result
    for name, est in single.estimates.items():
        print(label, name, float(est.psi).hex(), float(est.std_error).hex())


roles = dict(outcome="Y", treatment="A", covariates=covs, delta="Delta")
show("tmle", TMLE(**kw()).fit(frame, **roles))
show("drtmle_empty", DRTMLE(guard=(), **kw()).fit(frame, **roles))
show("drtmle_randomized", DRTMLE(randomized=True, **kw()).fit(frame, **roles))
