"""Shared fixtures for X153 probes (cleverly-tmle main 952a8ccf)."""
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment, DRTMLEMethod
from cleverly.datasets import make_linear_ate

ADJ = ("W1", "W2", "W3", "W4")

def lin_frame(n=1000, seed=2):
    return make_linear_ate(n, seed=seed)

def dr_method(**kw):
    opts = dict(reduced_outcome_learner=LinearRegression(), reduced_mechanism_residual_learner=LinearRegression(),
                reduced_treatment_learner=LogisticRegression(max_iter=1000))
    opts.update(kw)
    return DRTMLEMethod(**opts)

LIN = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000))
