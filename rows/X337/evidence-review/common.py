"""Shared pieces of the probes. Run with PYTHONPATH=<checkout>/src:<checkout>."""
import sys, warnings
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
warnings.filterwarnings("ignore")
class Known(RegressorMixin, BaseEstimator):
    def __init__(self, function, scale=1.0):
        self.function = function; self.scale = scale
    def fit(self, x, y, sample_weight=None): return self
    def predict(self, x): return np.asarray(self.function(np.asarray(x)) / self.scale, dtype=float)
class KnownClass(ClassifierMixin, Known):
    def fit(self, x, y, sample_weight=None):
        self.classes_ = np.array([0, 1]); return self
    def predict_proba(self, x):
        p = Known.predict(self, x); return np.column_stack([1 - p, p])
    def predict(self, x): return (Known.predict(self, x) > .5).astype(int)
def half(): return KnownClass(lambda x: np.full(len(x), .5))
def ex(x): return 1 / (1 + np.exp(-x))
def show(tag, r, names=None):
    for k, e in r.estimates.items():
        if names and k not in names: continue
        try: se, ci = e.std_error, e.ci
        except Exception as x: se, ci = np.nan, ("withheld", "")
        print(f"{tag:22s} {k:32s} psi={e.psi:.7g} se={se:.4g} plug={e.plugin_std_error:.4g} ci=({ci[0]:.7},{ci[1]:.7}) {e.inference} {e.support.label if e.support else None}")
def info(r):
    for g, f in getattr(r, "fluctuations", {}).items():
        fl = getattr(f, "outcome_floor", None)
        print("   ", g, "conv", f.converged, "it", f.n_iter, "fail", f.failure, "floor", None if fl is None else (fl.lower, 1-fl.upper, round(fl.events,2), fl.moved, fl.few_events))
def label(r):
    print("    reason:", next(iter(r.estimates.values())).support.reason[-420:])
