"""Probe: a dose-quantile cap on a dose whose median sits on a declared atom."""

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.interventions import DoseQuantile, Shift

rng = np.random.default_rng(5)
n = 3000
w = rng.normal(size=n)
atom = rng.uniform(size=n) < 0.4
a = np.where(atom, 3.0, 3.0 + 0.5 * w + rng.normal(size=n))
y = 1 / (1 + np.exp(-(0.4 * a + 0.3 * w - 1.0)))
y = rng.beta(20 * y, 20 * (1 - y))
frame = pd.DataFrame({"W": w, "A": a, "Y": y})
print("share at the atom", atom.mean(), "sample median", np.median(a))
policies = [
    Shift(0.5, cap=DoseQuantile(0.5), target="population", name="tuned"),
    Shift(0.0, cap=None),
]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    try:
        fit = (
            TMLE(
                policies=policies,
                q_bounds=(0.0, 1.0),
                outcome_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=500),
                density_bins=20,
                random_state=1,
                cross_fit=False,
            )
            .fit(
                frame,
                outcome="Y",
                treatment="A",
                covariates=["W"],
                treatment_kind="continuous",
                dose_atoms=(3.0,),
            )
            .single()
        )
        est = fit["ey_policy[tuned]"]
        print("fit ran: psi", est.psi, "se", getattr(est, "std_error", None) or getattr(est, "se_", None)); print([x for x in dir(est) if not x.startswith("_")][:40])
        terms = fit.nuisances.policies.curve_terms if hasattr(fit, "nuisances") else None
    except Exception as error:  # noqa: BLE001
        print("raised", type(error).__name__, str(error)[:400])
