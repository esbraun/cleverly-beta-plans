"""Probe: logistic_plugin on a continuous outcome against calc_varIC on the [0, 1] scale."""

import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.datasets import make_linear_ate
from cleverly.estimators import CTMLE, logistic_plugin

print(cleverly.__file__)
frame, _ = make_linear_ate(n=400, seed=3)
print(frame.columns.tolist())
covs = [c for c in frame.columns if c.startswith("W")]


class ConstantOutcome(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        self.m_ = float(np.mean(y))
        return self

    def predict(self, X):
        return np.full(np.asarray(X).shape[0], self.m_)


with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result = (
        CTMLE(
            outcome_learner=ConstantOutcome(),
            treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
            strategy="discrete",
            candidates=(tuple(covs[:2]),),
            cross_fit=False,
            estimands=("ate",),
            simultaneous=False,
            g_bounds=(0.01, 0.99),
        )
        .fit(frame, outcome="Y", treatment="A", covariates=covs)
        .single()
    )
data = result.data
sc = result.nuisance.scaler
print("range", sc.range)
y = sc.scale(data.outcome)
t = result.fluctuations["mean"].targeted
q, q0, q1 = t.observed, t.arms[0.0], t.arms[1.0]
g = result.nuisance.propensity.bounded(result.config.g_bounds)[:, 1]
a = data.treatment.astype(float)
h = a / g - (1 - a) / (1 - g)
dstar = (y - q) * h + q1 - q0 - (q1.mean() - q0.mean())
sel = result.ctmle_selection.selected_covariates
w = np.column_stack([np.ones(data.n)] + [data.covariates[:, data.covariate_names.index(s)] for s in sel])
term1 = np.mean(-(y - q)[:, None] * w * (a * (1 - g) / g + (1 - a) * g / (1 - g))[:, None], 0)
info = np.mean([np.outer(r, r) * gi * (1 - gi) for r, gi in zip(w, g)], 0)
ic = dstar + term1 @ np.linalg.inv(info) @ ((a - g)[:, None] * w).T
var_ic = np.var(ic, ddof=1) * sc.range**2
var_d = np.var(dstar, ddof=1) * sc.range**2
d = logistic_plugin(result)["ate"]
print("selected", sel, "corrected", d.correction_applied)
print("plugin_logistic", d.plugin_logistic_std_error, "R-formula", np.sqrt(var_ic / data.n))
print("plugin_std_error", result["ate"].plugin_std_error, "R varDstar", np.sqrt(var_d / data.n))
