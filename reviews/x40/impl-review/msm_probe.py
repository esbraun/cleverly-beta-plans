"""Probe: does a population-target tuned regimen under msm= carry the tuning term?"""

import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.interventions import DoseQuantile, Shift
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.msm import MSM
from tests import law_q_tuned as lawq

COLUMNS = {
    "outcome": "Y",
    "treatment": ["A1", "A2"],
    "baseline": ["W"],
    "time_varying": [[], ["L2"]],
    "continuous_treatment": ["A1", "A2"],
}
SETTINGS = dict(
    q_bounds=(0.0, 1.0),
    outcome_learner=LinearRegression(),
    pseudo_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=500),
    density_bins=20,
    random_state=1,
    simultaneous=False,
    n_folds=1,
)
frame = lawq.sample(1500, 11)
regimen = DynamicRegimen(
    "tuned",
    (
        Shift(1.0, cap=DoseQuantile(0.5), target="population"),
        Shift(1.0, cap=DoseQuantile(0.5), target="population"),
    ),
)
model = MSM(
    design=lambda label, horizon, w: np.ones((len(w), 1)),
    terms=("intercept",),
    design_kind="known",
)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    plain = LTMLE([regimen], **SETTINGS).fit(frame, **COLUMNS)
    try:
        with_msm = LTMLE([regimen], msm=model, **SETTINGS).fit(frame, **COLUMNS)
    except Exception as error:  # noqa: BLE001
        print("msm fit raised:", type(error).__name__, str(error)[:300])
        with_msm = None
fit = plain.fits["tuned"]
term = np.asarray(fit.tuning_term)
base = np.asarray(fit.influence_curve_scaled) - term
n = len(frame)
print("plain psi", plain.psi("ey_regimen[tuned]"))
print("plain SE (with term)", float(np.sqrt(np.mean(fit.influence_curve_scaled**2) / n)))
print("SE without term     ", float(np.sqrt(np.mean(base**2) / n)))
if with_msm is not None:
    for name in with_msm.names if hasattr(with_msm, "names") else []:
        print("msm", name, with_msm[name].psi, with_msm[name].se)
    print(with_msm.summary() if hasattr(with_msm, "summary") else with_msm)
