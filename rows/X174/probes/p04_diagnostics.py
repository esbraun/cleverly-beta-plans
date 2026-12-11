"""X174 p04: validation/longitudinal.py reports against hand computation (tmle 4b50873d).

Static always/never LTMLE on make_longitudinal (2 nodes, censoring), in sample, logistic
nuisances. Checks n_followed (followers uncensored through the node), share_assigned_1,
and the score report's convergence rows; prints the nuisance report's columns.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE

COLS = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
            time_varying=[[], ["L2"]], censoring=["C1", "C2"])

warnings.simplefilter("ignore")
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
frame = make_longitudinal(n=2000, seed=7)[0]
res = LTMLE({"always": 1, "never": 0}, n_folds=1, random_state=3,
            outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
            treatment_learner=LogisticRegression(max_iter=1000),
            censoring_learner=LogisticRegression(max_iter=1000)).fit(frame, **COLS)
sup = res.diagnostics.support()
t = sup.to_frame() if hasattr(sup, "to_frame") else sup
print(t)
print("censoring coding: C1 values", frame["C1"].value_counts(dropna=False).to_dict())
# Hand: followers of a static arm through node t = units with A1..At == arm and uncensored at t.
for arm, lab in ((1, "always"), (0, "never")):
    for node in (1, 2):
        ok = np.ones(len(frame), bool)
        for k in range(1, node + 1):
            ok &= frame[f"A{k}"].to_numpy() == arm
            ok &= res.data.node_present(k) if hasattr(res.data, "node_present") else True
        print(f"hand {lab} node {node}: followers present at node = {int(ok.sum())}")
sc = res.diagnostics.score_equations()
print(sc.to_frame() if hasattr(sc, "to_frame") else sc)
nu = res.diagnostics.nuisance() if hasattr(res.diagnostics, "nuisance") else None
if nu is not None:
    print(nu.to_frame() if hasattr(nu, "to_frame") else nu)
# Followers also uncensored after the node (C_k == 1 means observed on this dataset).
for arm, lab in ((1, "always"), (0, "never")):
    for node in (1, 2):
        ok = np.ones(len(frame), bool)
        for k in range(1, node + 1):
            ok &= (frame[f"A{k}"].to_numpy() == arm) & (frame[f"C{k}"].to_numpy() == 1)
        print(f"hand {lab} node {node}: followers uncensored through node = {int(ok.sum())}")
