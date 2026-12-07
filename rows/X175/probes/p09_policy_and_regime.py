"""P09: UG continuous-dose example; bound and planted confounder on shift, regime and MSM parameters."""
import numpy as np, traceback
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ModifiedTreatmentPolicyEffect, PointTreatment
from cleverly.datasets import make_shift_dose
from cleverly.interventions import Shift
from cleverly.sensitivity import ConfounderStrengthGrid

def attempt(label, f):
    try:
        r = f(); print(label, "->", r)
    except Exception as ex:
        print(label, "->", type(ex).__name__, str(ex)[:260])

shift_frame, _ = make_shift_dose(n=200, seed=21)
shift_study = CausalStudy(shift_frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), treatment_kind="continuous"))
shift_result = shift_study.estimate(
    ModifiedTreatmentPolicyEffect(policies=(Shift(0.0, cap=3.0, name="natural course"), Shift(0.5, cap=3.0, name="up half"))),
    outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False, learner_folds=2, random_state=21, simultaneous=False)
print(list(shift_result.estimates))
alias = "ate_policy[up half vs natural course]"
surf = shift_result.sensitivity.simulated_confounding(estimand=alias, grid=ConfounderStrengthGrid(treatment=(-0.25, 0.0, 0.25), outcome=(0.0, 0.25, 0.50)), benchmark_covariates=("W1", "W2"), random_state=21)
print(surf.summary())
attempt("ey_policy[natural course] surface (zero delta, must refuse by name)", lambda: shift_result.sensitivity.simulated_confounding(estimand="ey_policy[natural course]", grid=ConfounderStrengthGrid(treatment=(0.0, 0.25), outcome=(0.0,)), random_state=21))
attempt("shift bound", lambda: (lambda b: (b.lower, b.upper, b.features, b.limit_reading))(shift_result.sensitivity.omitted_confounding(estimand=alias)))
# planted confounder on a continuous dose: zero treatment column, nonzero outcome: contrast vs mean
# by hand: dose cell A' = A + k U, refit, compare
from cleverly.sensitivity.simulated_confounding import _draw_latent, _latent_child_seed
lat = _draw_latent(len(shift_frame), _latent_child_seed(21), None, "row", None)
df = shift_frame.copy(); df["A"] = df["A"] + 0.25 * lat; df["Y"] = df["Y"] - 0.25 * lat
hand = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), treatment_kind="continuous")).estimate(
    ModifiedTreatmentPolicyEffect(policies=(Shift(0.0, cap=3.0, name="natural course"), Shift(0.5, cap=3.0, name="up half"))),
    outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, learner_folds=2, random_state=21, simultaneous=False)[alias].psi
cell = [c for c in surf.cells if c.treatment_strength == 0.25 and c.outcome_strength == 0.25][0]
print("dose cell (0.25, 0.25) lib", cell.estimate, "hand", hand, "equal", np.isclose(cell.estimate, hand, rtol=1e-10))
print(surf.calibration_frame().to_string())
