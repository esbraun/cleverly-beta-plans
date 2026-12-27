"""Shared pieces. Run each script with PYTHONPATH=<checkout>/src; the variable X347 (off, drop) picks the rule in a checkout with the prototype."""
import warnings
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from cleverly.longitudinal import LTMLE, DynamicRegimen
warnings.filterwarnings("ignore")


class Const(ClassifierMixin, BaseEstimator):
    """Predicts a fixed probability."""
    def __init__(self, p=0.5): self.p = p
    def fit(self, x, y, sample_weight=None): self.classes_ = np.array([0, 1]); return self
    def predict_proba(self, x): return np.column_stack([np.full(len(x), 1 - self.p), np.full(len(x), self.p)])


rule = DynamicRegimen("rule", (lambda h: np.asarray(h["W"]).astype(int),), rule_kind="known")


def ltmle(regs, ref, hz, learner=None, mech=None, **kw):
    o = dict(simultaneous=False, random_state=0, n_folds=1, survival_model="hazard", targeting="iterative")
    o.update(kw)
    o = {k: v for k, v in o.items() if v is not None}
    return LTMLE(regs, reference=ref, horizons=hz, outcome_learner=learner or Const(), treatment_learner=mech or Const(), **o)


def table(r):
    out = {}
    for k, e in r.estimates.items():
        try: ci = tuple(round(float(c), 6) for c in e.ci)
        except Exception: ci = None
        out[k] = (float(e.psi), float(e.plugin_std_error), ci, e.inference)
    return out


def show(tag, r):
    conv = {k: (f.hazard.converged, f.hazard.n_iter, f.hazard.failure) for k, f in r.fits.items() if f.hazard is not None}
    for k, v in table(r).items(): print(f"{tag:18s} {k:30s} {v[0]:.7g} se {v[1]:.4g} ci {v[2]} {v[3]}")
    print("   ", conv)
