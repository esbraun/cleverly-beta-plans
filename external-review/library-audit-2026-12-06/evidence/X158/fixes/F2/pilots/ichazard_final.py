"""The interval-censored normal location hazard, as it would go into stratified_incremental_msm_properties.py."""
from __future__ import annotations

from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm
from sklearn.base import BaseEstimator, ClassifierMixin


class IntervalNormalHazard(BaseEstimator, ClassifierMixin):
    """The binned hazard of ``A | x ~ N(x' b, s^2)``, fitted by maximum likelihood.

    The pooled hazard design is ``[x (p columns), bin index, drop-first bin indicators]``
    (``cleverly.learners.density._long_expansion``). A record of bin ``j`` stops there with
    probability ``[S(e_j) - S(e_{j+1})] / S(e_j)``, ``S(e) = 1 - Phi((e - x' b) / s)``, the
    first bin open below (``e_0 = -inf``). The pooled Bernoulli likelihood of the records
    telescopes to the binned likelihood of the doses, so the fit is the interval-censored
    normal regression on the fit's own edges, which must be the library's
    (``bin_edges(A, default_density_bins(n))`` on the fitted rows).

    Parameters
    ----------
    edges : array-like
        The ``(B + 1,)`` bin edges of the density fit.
    """

    #: A fixed four-parameter maximum-likelihood fit.
    cleverly_learner_family = "donsker"

    def __init__(self, edges: Any = None) -> None:
        self.edges = edges

    def _split(self, design: Any) -> tuple[np.ndarray, np.ndarray]:
        values = np.asarray(design, dtype=float)
        edges = np.asarray(self.edges, dtype=float)
        hazards = edges.size - 2
        p = values.shape[1] - hazards
        if p < 0:
            raise ValueError("the design is narrower than the edges' hazard block")
        index = values[:, p]
        if np.any(index != np.round(index)) or index.min() < 0 or index.max() >= hazards:
            raise ValueError("the bin index column does not match the edges")
        indicators = values[:, p + 1 :]
        if not np.array_equal(indicators.argmax(axis=1) + indicators.any(axis=1), index):
            raise ValueError("the bin indicators do not match the bin index")
        return values[:, :p], index.astype(np.int64)

    def _bounds(self, covariates: np.ndarray, index: np.ndarray, theta: np.ndarray):
        edges = np.asarray(self.edges, dtype=float)
        mean = theta[0] + covariates @ theta[1:-1]
        scale = np.exp(theta[-1])
        lower = np.where(index == 0, -np.inf, edges[index])
        return (lower - mean) / scale, (edges[index + 1] - mean) / scale

    @staticmethod
    def _log_stay(lower: np.ndarray, upper: np.ndarray) -> np.ndarray:
        """``log(1 - hazard) = log S(upper) - log S(lower)``, at most 0."""
        return np.minimum(norm.logsf(upper) - norm.logsf(lower), 0.0)

    def fit(self, design: Any, target: Any, sample_weight: Any = None) -> IntervalNormalHazard:
        covariates, index = self._split(design)
        stop = np.asarray(target, dtype=float)
        weight = np.ones(stop.size) if sample_weight is None else np.asarray(sample_weight, float)
        # Records repeat: one row per distinct (x, bin, target) with its summed weight.
        keys, inverse = np.unique(
            np.column_stack([covariates, index, stop]), axis=0, return_inverse=True
        )
        weight = np.bincount(inverse.ravel(), weights=weight) / weight.sum()
        covariates, index, stop = keys[:, :-2], keys[:, -2].astype(np.int64), keys[:, -1]
        edges = np.asarray(self.edges, dtype=float)
        start = np.r_[np.median(edges), np.zeros(covariates.shape[1]), np.log((edges[-2] - edges[1]) / 4)]
        design1 = np.column_stack([np.ones(index.size), covariates])

        def loss(theta: np.ndarray) -> tuple[float, np.ndarray]:
            lower, upper = self._bounds(covariates, index, theta)
            stay = self._log_stay(lower, upper)
            log_hazard = np.log(-np.expm1(np.minimum(stay, -1e-300)))
            loglik = np.where(stop == 1.0, log_hazard, stay)
            # d stay / d theta through the normal hazard h(u) = phi(u) / S(u).
            h_low = np.where(np.isfinite(lower), np.exp(norm.logpdf(lower) - norm.logsf(lower)), 0.0)
            h_up = np.exp(norm.logpdf(upper) - norm.logsf(upper))
            u_low = np.where(np.isfinite(lower), lower, 0.0)
            scale = np.exp(theta[-1])
            d_stay = np.column_stack(
                [design1 * ((h_up - h_low) / scale)[:, None], h_up * upper - h_low * u_low]
            )
            # d loglik / d stay: 1 if survived, -e^stay / (1 - e^stay) if stopped.
            ratio = np.exp(stay - log_hazard)
            slope = np.where(stop == 1.0, -ratio, 1.0)
            return -float(weight @ loglik), -(weight * slope) @ d_stay

        fit = minimize(loss, start, jac=True, method="BFGS", options={"gtol": 1e-8, "maxiter": 500})
        self.coef_ = fit.x
        self.converged_ = bool(fit.success)
        self.n_iter_ = int(fit.nit)
        self.gradient_ = float(np.abs(fit.jac).max())
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, design: Any) -> np.ndarray:
        covariates, index = self._split(design)
        lower, upper = self._bounds(covariates, index, self.coef_)
        hazard = -np.expm1(self._log_stay(lower, upper))
        return np.column_stack([1.0 - hazard, hazard])
