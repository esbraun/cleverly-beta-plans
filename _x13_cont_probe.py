import sys, warnings
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import Shift
from cleverly.longitudinal import LTMLE, DynamicRegimen, LongitudinalData

def panel(n=500, seed=3):
    rng = np.random.default_rng(seed)
    w = rng.integers(0, 2, n).astype(float)
    d = rng.uniform(0, 2, n) + 0.5 * w
    frame = {"W": w, "D": d}
    alive = np.ones(n, bool)
    for k in (1, 2, 3):
        frame[f"D{k}"] = np.where(alive, d, np.nan)
        c = np.where(alive, rng.binomial(1, 0.92, n).astype(float), np.nan)
        frame[f"C{k}"] = c
        y = rng.binomial(1, 1 / (1 + np.exp(2.0 - 0.6 * d + 0.4 * w)), n).astype(float)
        frame[f"Y{k}"] = np.where(alive & (c == 1), y, np.nan)
        alive = alive & (c == 1) & (y == 0)
    return pd.DataFrame(frame)

from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
class Dedup(BaseEstimator):
    def __init__(self, base=None): self.base = base
    def _cols(self, X):
        X = np.asarray(X, float)
        return X[:, self.keep_]
    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X, float)
        _, idx = np.unique(np.round(X, 12), axis=1, return_index=True)
        self.keep_ = np.sort(idx)
        from sklearn.base import clone
        self.model_ = clone(self.base).fit(X[:, self.keep_], y, sample_weight=sample_weight)
        self.classes_ = getattr(self.model_, "classes_", None)
        return self
    def predict_proba(self, X): return self.model_.predict_proba(self._cols(X))
    def predict(self, X): return self.model_.predict(self._cols(X))
class DedupC(Dedup, ClassifierMixin): pass
class DedupR(Dedup, RegressorMixin): pass
frame = panel()
cols = dict(baseline=["W"], censoring=["C1","C2","C3"], outcome=["Y1","Y2","Y3"])
settings = dict(n_folds=1, outcome_learner=DedupC(LogisticRegression(max_iter=1000)), pseudo_learner=DedupR(LinearRegression()), treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=DedupC(LogisticRegression(max_iter=1000)), simultaneous=False)
up = Shift(0.5, cap=None); nat = Shift(0.0, cap=None)
held = LTMLE({"up": up}, **settings).fit(frame, treatment="D", continuous_treatment=["D"], **cols)
copied = LTMLE({"up": DynamicRegimen("up", (up, nat, nat))}, **settings).fit(frame, treatment=["D1","D2","D3"], continuous_treatment=["D1","D2","D3"], **cols)
for name in held.estimates:
    print(name, held[name].psi, copied[name].psi, np.max(np.abs(held[name].influence_curve - copied[name].influence_curve)))
print(sorted(held.mechanism.densities), sorted(copied.mechanism.densities))
fh = held.fits["up @ t=3"]; fc = copied.fits["up @ t=3"]
for sh, sc in zip(fh.steps, fc.steps):
    m = sh.at_risk
    print(sh.time, "clever", np.max(np.abs(sh.clever[m] - sc.clever[m])), "initial", np.max(np.abs(sh.initial[m] - sc.initial[m])), "pseudo", np.max(np.abs(sh.pseudo_outcome[m]-sc.pseudo_outcome[m])))
