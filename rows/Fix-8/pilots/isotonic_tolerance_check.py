# Fix-8 Part G pre-implementation check (2026-11-13): does the LG binding depend on the logistic solver's tolerance?
# Run from the partG worktree venv: python isotonic_tolerance_check.py <R> <seed0> <sklearn|sktight|newton|cells|dummypseudo> <ridge> <node-2 always hazard>
# Readings (R=300, seed0=7000, LG: hazard 0.02, retention 0.25): sklearn default tol 1e-4: bind 0.577, max 7.1e-4 SE; sklearn tol 1e-12: bind 0.20, max 1.7e-8 SE; damped-Newton MLE ridge 1e-9: bind 0.03, max 4.5e-11 SE. Horizon-2 std_error withheld (constant node-2 target) on 0.597 of draws.
import warnings, sys, time, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle-partG"); sys.path.insert(0, "/home/user/cleverly-tmle-partG/src")
from scipy.special import expit, logit
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.longitudinal import LTMLE
from tests import discrete_law_survival as m
from tests.studies.ltmle_survival_properties import sample
from tests.studies.canonical_ltmle import G_BOUNDS, declared_regimens
RIDGE = float(sys.argv[4]) if len(sys.argv) > 4 else 1e-6
def newton_logistic(design, target, weight):
    x = np.column_stack([np.ones(len(target)), design]); beta = np.zeros(x.shape[1])
    beta[0] = logit(np.clip(np.average(target, weights=weight), 1e-6, 1 - 1e-6))
    pen = np.full(x.shape[1], RIDGE)
    def obj(b):
        eta = x @ b
        return -np.sum(weight * (target * eta - np.logaddexp(0, eta))) + 0.5 * np.sum(pen * b * b)
    for _ in range(500):
        p = expit(x @ beta); g = x.T @ (weight * (target - p)) - pen * beta
        h = (x * (weight * p * (1 - p))[:, None]).T @ x + np.diag(pen)
        step = np.linalg.solve(h, g)
        if np.max(np.abs(step)) < 1e-11 or np.max(np.abs(g)) < 1e-11: return beta + step
        t = 1.0
        if np.max(np.abs(step)) >= 1.0:
            f = obj(beta)
            while obj(beta + t * step) > f - 1e-4 * t * (g @ step) and t > 1e-8: t /= 2
        beta = beta + t * step
    raise RuntimeError(f"nc {design.shape} {target.mean()} {np.abs(g).max()}")
class Logistic(BaseEstimator, ClassifierMixin):
    def fit(self, X, y, sample_weight=None):
        y = np.asarray(y, float); w = np.ones(len(y)) if sample_weight is None else np.asarray(sample_weight, float)
        self.beta_ = newton_logistic(np.asarray(X, float), y, w); self.classes_ = np.array([0.0, 1.0]); return self
    def predict_proba(self, X):
        p = expit(self.beta_[0] + np.asarray(X, float) @ self.beta_[1:]); return np.column_stack([1 - p, p])
R = int(sys.argv[1]); seed0 = int(sys.argv[2]); lrn = sys.argv[3]
h2 = m.H2.copy(); h2[:, 1, :, 1] = float(sys.argv[5]) if len(sys.argv) > 5 else 0.02
C2 = m.C2.copy(); C2[:, 1, :, 1] = 0.25; m.C2 = C2
probs = np.array([m._mass_of(p, None, h2) for p in m.SUPPORT]); probs /= probs.sum()
T1 = 0.375
def learners():
    if lrn == "cells": return dict(outcome_learner=m.CellMeans(), pseudo_learner=m.CellMeans(), treatment_learner=m.CellMeans(), censoring_learner=m.CellMeans())
    if lrn == "newton": L = Logistic
    elif lrn == "sktight": L = lambda: LogisticRegression(C=np.inf, max_iter=100000, tol=1e-12)
    elif lrn == "dummypseudo":
        from sklearn.dummy import DummyRegressor
        return dict(outcome_learner=LogisticRegression(C=np.inf, max_iter=2000), pseudo_learner=DummyRegressor(), treatment_learner=LogisticRegression(C=np.inf, max_iter=2000), censoring_learner=LogisticRegression(C=np.inf, max_iter=2000))
    else: L = lambda: LogisticRegression(C=np.inf, max_iter=2000)
    return dict(outcome_learner=L(), pseudo_learner=LinearRegression(), treatment_learner=L(), censoring_learner=L())
rows = []; t0 = time.time()
for rep in range(R):
    fr = sample(probs, 2000, seed0 + rep)
    res = LTMLE(declared_regimens(m.REGIMEN_SPEC), reference=m.REGIMEN_REFERENCE, n_folds=1, g_bounds=G_BOUNDS, simultaneous=False, isotonic=True, max_iter=100, tol=1e-10, random_state=0, **learners()).fit(
        fr, outcome=["Y1", "Y2"], treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
    mv = {(rg, h): after - before for rg, _c, h, before, after in res.isotonic_moves}
    e1 = res.estimates["risk_regimen[always @ t=1]"]
    e1u = res.estimates["risk_regimen[always @ t=2]"]
    try:
        float(e1u.std_error); const2 = 0
    except Exception:
        const2 = 1
    rows.append(dict(const2=const2, psi2=float(e1u.psi), move1=mv.get(("always", 1), 0.0), se1=float(e1.std_error), psi1=float(e1.psi), nmoves=len(res.isotonic_moves), others=";".join(f"{k}" for k in mv if k[0] != "always")))
d = pd.DataFrame(rows); b = d[d.move1.abs() > 1e-12]; r = (b.move1.abs() / b.se1)
print("t2 withheld share", d.const2.mean(), "cov1", (abs(d.psi1-0.375) <= 1.96*d.se1).mean(), "sd/se", d.psi1.std()/d.se1.mean()); print(lrn, seed0, "R", R, "bind", len(b) / R, "max", r.max() if len(b) else 0, "median", r.median() if len(b) else 0, "sec/fit", (time.time() - t0) / R, "other regimens moved", (d.others != "").mean())
