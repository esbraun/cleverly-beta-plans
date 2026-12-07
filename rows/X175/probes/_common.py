"""Shared fixtures for X175 probes (pinned cleverly-tmle main 4e57880a)."""
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate

ADJ = ("W1", "W2", "W3", "W4")

def guide_fit(n=1000, seed=1, **kw):
    frame, truth = make_linear_ate(n, seed=seed)
    study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
    opts = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
                cross_fit=False, random_state=1)
    opts.update(kw)
    return frame, study, study.estimate(ATE(), **opts)
