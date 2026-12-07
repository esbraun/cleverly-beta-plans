"""X157-F1 repro: one-intervention IncrementalEffect on a point design (main pinned in progress.md)."""
import traceback
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as cv
from cleverly import IncrementalEffect, IncrementalMean
from cleverly.interventions import Incremental

rng = np.random.default_rng(0)
n = 2000
W = rng.normal(size=n)
A = rng.binomial(1, 1 / (1 + np.exp(-W)))
Y = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * W + A - 0.5))))
df = pd.DataFrame({"W": W, "A": A, "Y": Y})

def run(label, estimand):
    print(f"== {label}")
    try:
        study = cv.CausalStudy(df, design=cv.PointTreatment(treatment="A", outcome="Y", adjustment=("W",)))
        res = study.estimate(estimand, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression())
        print(" estimates:", list(getattr(res, "estimates", {}) or {}))
        print(" to_frame rows:", len(res.to_frame()))
        print(res.summary())
    except Exception as exc:
        print(" RAISED", type(exc).__name__, str(exc)[:300])
        traceback.print_exc(limit=-3)

run("IncrementalEffect one intervention", IncrementalEffect([Incremental(2.0)]))
run("IncrementalMean one intervention", IncrementalMean([Incremental(2.0)]))
run("IncrementalEffect two interventions", IncrementalEffect([Incremental(1.0, name="obs"), Incremental(2.0, name="dbl")]))
