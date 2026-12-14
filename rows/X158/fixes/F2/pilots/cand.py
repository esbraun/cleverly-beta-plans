"""Candidate hazard learners on the library's pooled design [W (p cols), bin index, drop-first indicators]."""
from typing import Any
import numpy as np
from scipy import sparse
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


class CellHazardDesign(BaseEstimator, TransformerMixin):
    """Hazard features by covariate cell, for discrete covariates.

    "saturated": [indicators, cell one-hot, cell one-hot x indicators] (sparse): every
    (cell, bin) hazard free, the deviations from the pooled shape penalised.
    "poly": [indicators, cell one-hot x (1, b, b^2, b^3)], b the bin index over the hazard count.
    """

    def __init__(self, p: int = 2, form: str = "saturated", degree: int = 3) -> None:
        self.p = p
        self.form = form
        self.degree = degree

    def fit(self, X: Any, y: Any = None):
        design = np.asarray(X, dtype=float)
        self.cells_ = np.unique(design[:, : self.p], axis=0)
        return self

    def _cell(self, w):
        match = np.all(w[:, None, :] == self.cells_[None, :, :], axis=2)
        if not match.any(axis=1).all():
            raise ValueError("a covariate cell the hazard was not fitted on")
        return match.argmax(axis=1)

    def transform(self, X: Any):
        design = np.asarray(X, dtype=float)
        p = int(self.p)
        cell = self._cell(design[:, :p])
        n, c = design.shape[0], self.cells_.shape[0]
        indicators = design[:, p + 1 :]
        k = indicators.shape[1]
        if self.form == "saturated":
            rows = np.arange(n)
            onehot = sparse.csr_matrix((np.ones(n), (rows, cell)), shape=(n, c))
            bin_ = design[:, p].astype(int)  # 0 = base bin (no indicator)
            on = bin_ > 0
            inter = sparse.csr_matrix(
                (np.ones(on.sum()), (rows[on], cell[on] * k + bin_[on] - 1)), shape=(n, c * k)
            )
            return sparse.hstack([sparse.csr_matrix(indicators), onehot, inter], format="csr")
        if self.form == "rw2":
            # cell x [1, b, (b - j)_+ for j = 1..k]: spans every (cell, bin) hazard; ridge on the
            # hinge coefficients is a second-difference penalty on the cell's hazard deviation.
            b = design[:, p]
            rows = np.arange(n)
            onehot = sparse.csr_matrix((np.ones(n), (rows, cell)), shape=(n, c))
            lin = sparse.csr_matrix((b, (rows, cell)), shape=(n, c))
            j = np.arange(1, k + 1)
            hinge = np.maximum(b[:, None] - j[None, :], 0.0)
            r_, j_ = np.nonzero(hinge)
            inter = sparse.csr_matrix(
                (hinge[r_, j_], (r_, cell[r_] * k + j_)), shape=(n, c * k)
            )
            return sparse.hstack([sparse.csr_matrix(indicators), onehot, lin, inter], format="csr")
        if self.form == "poly":
            b = design[:, p] / (k + 1.0)
            onehot = (cell[:, None] == np.arange(c)[None, :]).astype(float)
            powers = np.column_stack([b**j for j in range(self.degree + 1)])
            inter = (onehot[:, :, None] * powers[:, None, :]).reshape(n, -1)
            return np.column_stack([indicators, inter])
        raise ValueError(self.form)


def saturated(C: float = 100.0):
    return make_pipeline(
        CellHazardDesign(p=2, form="saturated"), LogisticRegression(C=C, max_iter=5000)
    )


def rw2(C: float = 1.0):
    return make_pipeline(CellHazardDesign(p=2, form="rw2"), LogisticRegression(C=C, max_iter=10000))


def poly(degree: int = 3, C: float = 100.0):
    return make_pipeline(
        CellHazardDesign(p=2, form="poly", degree=degree), StandardScaler(),
        LogisticRegression(C=C, max_iter=5000),
    )


def get(name: str):
    from tests.studies.dose_response import hazard_learner
    if name == "sieve":
        return hazard_learner(2)
    if name.startswith("sat"):
        return saturated(float(name[3:] or 100))
    if name.startswith("rw2_"):
        return rw2(float(name[4:]))
    if name.startswith("poly"):
        deg, _, c = name[4:].partition("c")
        return poly(int(deg or 3), float(c) if c else 100.0)
    raise ValueError(name)
