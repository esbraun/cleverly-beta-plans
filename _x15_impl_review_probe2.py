"""X15 implementation review probe 2: simulated confounding continuity through the study API."""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment, TMLEMethod
from cleverly.sensitivity import simulated_confounding
from cleverly.sensitivity.simulated_confounding import ConfounderStrengthGrid

warnings.simplefilter("ignore")


def frame(n=1500, seed=3):
    rng = np.random.default_rng(seed)
    w1 = rng.normal(size=n)
    w2 = rng.binomial(1, 0.5, size=n).astype(float)
    g1 = np.where(w2 == 1, 0.8, 0.2)
    a = rng.binomial(1, g1).astype(float)
    y = rng.binomial(1, expit(-0.5 + 0.8 * a + 0.9 * w1 - 0.6 * w1**2 + 1.5 * a * w2 + 0.8 * w2)).astype(float)
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y, "p0": 1 - g1, "p1": g1})


f = frame()
for known in (True, False):
    design = PointTreatment(
        outcome="Y",
        treatment="A",
        adjustment=("W1", "W2"),
        treatment_probabilities={0.0: "p0", 1.0: "p1"} if known else None,
    )
    study = CausalStudy(f, design=design)
    effect = study.identify(ATE())
    res = effect.estimate(
        TMLEMethod().with_overrides(
            outcome_learner=LogisticRegression(max_iter=1000),
            treatment_learner=DummyClassifier(strategy="prior"),
            cross_fit=False,
            random_state=0,
        )
    )
    print("known" if known else "estimated", "fit ate", res.estimates["ate"].psi)
    out = simulated_confounding(
        res, "ate", grid=ConfounderStrengthGrid(treatment=(0.0, 0.01), outcome=(0.0, 0.01)), random_state=0
    )
    print("dropped flag", out.known_mechanism_dropped)
    fr = out.to_frame()
    cols = [c for c in fr.columns if c in ("treatment_strength", "outcome_strength", "estimate", "psi", "shift", "simulated_estimate", "mean_estimate")]
    print(fr.columns.tolist())
    print(fr[cols] if cols else fr.head())
