import warnings
from functools import partial

import numpy as np

from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
from tests import discrete_law_competing as competing
from tests import discrete_law_longitudinal as binary_law
from tests import discrete_law_longitudinal_multivalue as law
from tests import discrete_law_longitudinal_policy as policy
from tests import discrete_law_survival as survival

warnings.simplefilter("ignore")

# survival
fit = LTMLE(
    {"never": 0, "draw": policy.survival_regimen()},
    outcome_learner=survival.CellMeans(),
    pseudo_learner=survival.CellMeans(),
    treatment_learner=survival.CellMeans(),
    censoring_learner=survival.CellMeans(),
    n_folds=1,
    g_bounds=(1e-8, 1.0 - 1e-8),
    simultaneous=False,
).fit(
    survival.frame(),
    outcome=["Y1", "Y2"],
    treatment=["A1", "A2"],
    censoring=["C1", "C2"],
    baseline=["W"],
    time_varying=[[], ["L2"]],
)
print(list(fit.estimates)[:6])
rows = survival.first_row_of()
for h in (1, 2):
    name = f"risk_regimen[draw @ t={h}]"
    truth = policy.functional_policy_survival(survival.PROBS, h)
    eif = policy.eif(lambda p: policy.functional_policy_survival(p, h), survival.PROBS)
    print(name, fit.psi(name) - truth, np.max(np.abs(fit.influence_curves[name][rows] - eif)))

fit = LTMLE(
    {"never": 0, "draw": policy.survival_regimen()},
    outcome_learner=competing.CellMeans(),
    pseudo_learner=competing.CellMeans(),
    treatment_learner=competing.CellMeans(),
    censoring_learner=competing.CellMeans(),
    n_folds=1,
    g_bounds=(1e-8, 1.0 - 1e-8),
    simultaneous=False,
).fit(
    competing.frame(),
    outcome=competing.outcome_columns(),
    treatment=["A1", "A2"],
    censoring=["C1", "C2"],
    baseline=["W"],
    time_varying=[[], ["L2"]],
)
rows = competing.first_row_of()
for cause in competing.CAUSES:
    for h in (1, 2):
        name = f"cif_regimen[draw, {cause} @ t={h}]"
        f = partial(policy.functional_policy_competing, cause=cause, horizon=h)
        truth = f(competing.PROBS)
        eif = policy.eif(f, competing.PROBS)
        print(name, fit.psi(name) - truth, np.max(np.abs(fit.influence_curves[name][rows] - eif)))

# MSM over low, mix, taper: nonuniform non-saturated
labels = ("low", "mix", "taper")
dose = {"low": 0.0, "mix": 1.0, "taper": 2.5}
for folds in (1, 5):
    msm = MSM(
        design=lambda label, horizon, w: np.column_stack([np.ones(len(w)), np.full(len(w), dose[label])]),
        terms=("intercept", "dose"),
        design_kind="known",
        weights=lambda label, horizon, w: np.full(len(w), 1.0 + dose[label]),
        weights_kind="known",
    )
    fit = LTMLE(
        policy.regimens(labels),
        msm=msm,
        outcome_learner=binary_law.CellMeans(),
        pseudo_learner=binary_law.CellMeans(),
        treatment_learner=law.CellProbabilities(),
        n_folds=folds,
        g_bounds=(1e-8, 1.0 - 1e-8),
        simultaneous=False,
        random_state=1,
    ).fit(law.frame(), outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])
    print(folds, {k: v.psi for k, v in fit.estimates.items()})
    # projection of truths
    X = np.array([[1.0, dose[l]] for l in labels])
    h = np.array([1.0 + dose[l] for l in labels])
    y = np.array([policy.TRUTH[f"ey_regimen[{l}]"] for l in labels])
    beta = np.linalg.solve(X.T @ (h[:, None] * X), X.T @ (h * y))
    print("truth beta", beta)
