"""Probe: the library's dPhi_n/dtheta_t on law Q against the oracle derivative."""

import sys
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor as HGB

from cleverly.interventions import DoseQuantile, Shift
from cleverly.longitudinal import LTMLE, DynamicRegimen
from tests import law_q_tuned as lawq

COLUMNS = {
    "outcome": "Y",
    "treatment": ["A1", "A2"],
    "baseline": ["W"],
    "time_varying": [[], ["L2"]],
    "continuous_treatment": ["A1", "A2"],
}
n = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
law = lawq.LawQ()
print("oracle dPhi/dtheta node1", law.derivative(1), "node2", law.derivative(2))
for seed in (11, 12, 13):
    frame = lawq.sample(n, seed)
    regimen = DynamicRegimen(
        "tuned",
        (
            Shift(1.0, cap=DoseQuantile(0.5), target="population"),
            Shift(1.0, cap=DoseQuantile(0.5), target="population"),
        ),
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = LTMLE(
            [regimen],
            q_bounds=(0.0, 1.0),
            outcome_learner=HGB(max_iter=300, learning_rate=0.05, random_state=0),
            pseudo_learner=HGB(max_iter=300, learning_rate=0.05, random_state=0),
            treatment_learner=LogisticRegression(max_iter=500),
            density_bins=20,
            random_state=1,
            simultaneous=False,
            n_folds=1,
        ).fit(frame, **COLUMNS)
    fit = result.fits["tuned"]
    print(
        f"n={n} seed={seed} library dPhi_n:",
        [float(d[0]) for d in fit.tuning_derivatives],
        "psi",
        round(result.psi("ey_regimen[tuned]"), 4),
        "truth",
        round(law.psi(), 4),
    )
