"""X351: CTMLE(strategy="oat", oat_design="per_arm") with a projection, shipped and repaired, at three codings."""
import sys, warnings
import probe, prototype
import cleverly.estimators.tmle  # noqa: F401
from sklearn.linear_model import LinearRegression, LogisticRegression
import numpy as np
from cleverly.estimators import CTMLE
warnings.simplefilter("ignore")
T = sys.modules["cleverly.estimators.targeting"]
for how in ("shipped", "repaired"):
    if how == "repaired":
        prototype.install("info")
    for kw in ({}, {"targeting": "one_step"}, {"targeting": "one_step", "stopping": "scaled_var"}):
        out = []
        for lo, hi in ((0, 1), (50, 60), (0, 1000)):
            f = probe.frame(0, 600, "age")
            f["V"] = lo + (hi - lo) * f["V"]
            r = CTMLE(strategy="oat", oat_design="per_arm", outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(C=np.inf, max_iter=10000), simultaneous=False, random_state=0, q_bounds=(-10.0, 25.0), **kw, **probe.axis("difference")).fit(f, outcome="Y", treatment="A", covariates=["V", "W"]).single()
            out.append(round(list(r.estimates.values())[-1].psi * (hi - lo), 5))
        print(how, kw, out)
