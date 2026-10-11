import sys

import numpy as np

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
import cleverly  # noqa: E402

assert "beta-x13" in cleverly.__file__, cleverly.__file__
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

from cleverly.longitudinal import LTMLE  # noqa: E402
from tests.discrete_law_longitudinal import CellMeans  # noqa: E402
from tests.unit.test_no_censoring_node import _panel  # noqa: E402

frame = _panel(n=600, seed=4)
frame.loc[frame.index[:50], "C1"] = 0.0
for col in ["Y1", "A2", "C2", "Y2", "A3", "C3", "Y3"]:
    frame.loc[frame.index[:50], col] = np.nan


def fit(treatment, learners):
    return LTMLE({"t": 1, "c": 0}, n_folds=1, **learners).fit(
        frame,
        outcome=["Y1", "Y2", "Y3"],
        treatment=treatment,
        baseline=["W"],
        censoring=["C1", "C2", "C3"],
    )


cell = dict(outcome_learner=CellMeans(), treatment_learner=CellMeans(), censoring_learner=CellMeans())
held = fit("A1", cell)
copied = fit(["A1", "A2", "A3"], cell)
for name in held.estimates:
    a, b = held[name], copied[name]
    print(name, a.psi, b.psi, a.psi == b.psi, np.array_equal(a.influence_curve, b.influence_curve) if hasattr(a, "influence_curve") else None)
print(held.summary())
glm = dict(
    outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000, C=0.01),
    censoring_learner=LogisticRegression(max_iter=1000),
)
h2 = fit("A1", glm)
c2 = fit(["A1", "A2", "A3"], glm)
for name in h2.estimates:
    print(name, h2[name].psi, c2[name].psi)
print(h2.diagnostics.nuisance_models().omissions)
print("copied g2", np.unique(np.round(c2.mechanism.treatment[1]["t"], 6))[:10])
print("held g2", np.unique(h2.mechanism.treatment[1]["t"])[:5])
