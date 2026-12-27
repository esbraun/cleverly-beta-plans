"""A caller edits the frame in place after the fit: does the kept result's data, refit and truncation curve move?"""
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.datasets import make_linear_ate, make_longitudinal
print("pandas", pd.__version__)
f, _ = make_linear_ate(n=600, seed=3)
def one(edit, tag, frame=None):
    d = (f if frame is None else frame).copy()
    r = TMLE(estimands=("ate",), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0).fit(d, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"]).single()
    y0 = r.data.outcome.copy(); p0 = r.estimator.refit(r.data)["ate"].psi; edit(d)
    print(f"{tag:42s} fit {r['ate'].psi:.4f} refit before {p0:.4f} after {r.estimator.refit(r.data)['ate'].psi:.4f} rows changed {int((y0 != r.data.outcome).sum())}")
def loc(d): d.loc[d.A == 1, "Y"] = 0.0
def iloc(d): d.iloc[:300, d.columns.get_loc("Y")] = 0.0
def aug(d): d["Y"] += 5 * d["A"]
def clip(d): d["Y"] = d["Y"].clip(0, 1)
for e, t in ((loc, 'df.loc[mask, "Y"] = 0'), (iloc, "df.iloc[:300, j] = 0"), (aug, 'df["Y"] += ...'), (clip, 'df["Y"] = ...')): one(e, t)
fr, _ = make_longitudinal(n=500, seed=12); d = fr.copy()
r = LTMLE({"always": 1, "never": 0}, outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(), cross_fit=False, random_state=5, simultaneous=False) if False else None
e = LTMLE({"always": 1, "never": 0}, outcome_learner=LogisticRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(), random_state=5, simultaneous=False)
r = e.fit(d, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
k = next(iter(r.estimates)); p0 = r.estimator.refit(r.data)[k].psi; y0 = r.data.outcome.copy(); d.loc[d.A1 == 1, "Y"] = 0.0
print("longitudinal", round(p0, 4), round(r.estimator.refit(r.data)[k].psi, 4), "rows changed", int((np.nan_to_num(y0) != np.nan_to_num(r.data.outcome)).sum()))
