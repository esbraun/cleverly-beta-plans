"""Shared pieces of the X333 check, for cleverly-tmle at 0c2e4d0b. Run each script with PYTHONPATH=rows/X333/evidence:rows/X333/evidence-review."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np, pandas as pd, warnings
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
from singular_fold import axis, TMLE          # also leaves the singular fold's own values out (R1)
from cleverly.learners.crossfit import random_partition
from cleverly import effect_modification as em
from cleverly.estimators import targeting as tg
warnings.filterwarnings("ignore")


class CodingFree(RegressorMixin, BaseEstimator):
    """Least squares on inputs scaled to [0, 1] by known bounds of V, so no coding reaches it."""
    def __init__(self, lo=0.0, hi=1.0, col=1): self.lo, self.hi, self.col = lo, hi, col
    def _x(self, X):
        X = np.array(X, dtype=float); X[:, self.col] = np.round((X[:, self.col] - self.lo) / (self.hi - self.lo)); return X
    def fit(self, X, y, sample_weight=None):
        self.m_ = LinearRegression().fit(self._x(X), y, sample_weight); return self
    def predict(self, X): return self.m_.predict(self._x(X))


_project = em.EffectModificationSet.project


def independent_columns(self, q, w):
    """Section 3 item 3: a log-ratio projection on a maximal independent set of columns."""
    if self.scale != "log_ratio": return _project(self, q, w)
    phi = self.design; s = np.sqrt((phi**2).mean(0)); keep = []
    for j in range(phi.shape[1]):
        if s[j] > 0 and np.linalg.matrix_rank(phi[:, keep + [j]] / s[keep + [j]], tol=1e-8 * np.sqrt(len(phi))) == len(keep) + 1: keep.append(j)
    if len(keep) == phi.shape[1]: return _project(self, q, w)
    from dataclasses import replace
    small = replace(self, design=phi[:, keep], terms=tuple(self.terms[j] for j in keep))
    f = _project(small, q, w); b = np.zeros(phi.shape[1]); b[keep] = f.beta
    return replace(f, beta=b)


em.EffectModificationSet.project = independent_columns


from singular_fold import _orig


def _leave_out(self, *a, **k):
    """R1: a fold whose projection has no unique solution reports nothing."""
    try: return _orig(self, *a, **k)
    except (np.linalg.LinAlgError, ValueError): return {}


TMLE._fold_estimates = _leave_out


def folds(n, seed, k=5): return [t for _, t in random_partition(n, k, seed=seed)]


def last(res): return list(res.estimates.values())[-1]
