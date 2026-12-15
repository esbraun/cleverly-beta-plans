"""X168 probe 03: positivity failures on TimeToEvent: warnings and labels."""
import warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.datasets import make_point_survival
base, truth = make_point_survival(n=1500, seed=1, n_times=4)
LR = LogisticRegression(max_iter=1000)
for label, kw in [("iterated", dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression())),
                  ("hazard", dict(outcome_learner=LR, survival_model="hazard", targeting="one_step"))]:
    g = base.copy(); g["A"] = g["W1"]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = CausalStudy(g, design=TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))).estimate(
            RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(4,)), treatment_learner=LR, censoring_learner=LR, cross_fit=False, **kw)
    e = r["ate_regimen[arm1 vs arm0 @ t=4]"]
    print(label, e.psi, e.ci, e.support.label, e.support.reason if hasattr(e.support, "reason") else "")
    for x in w: print("   W:", x.category.__name__, str(x.message)[:250])
    print(r.summary())
import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(r.diagnostics.support().to_frame())
