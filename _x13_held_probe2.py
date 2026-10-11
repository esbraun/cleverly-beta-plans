import sys

import numpy as np

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
import cleverly  # noqa: E402

assert "beta-x13" in cleverly.__file__, cleverly.__file__
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

from cleverly.interventions import Shift, Stochastic  # noqa: E402
from cleverly.longitudinal import LTMLE, DynamicRegimen  # noqa: E402
from tests.unit.test_no_censoring_node import _panel  # noqa: E402

frame = _panel(n=600, seed=4)
frame["W2"] = np.random.default_rng(1).normal(size=len(frame))
glm = dict(
    outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    censoring_learner=LogisticRegression(max_iter=1000),
)
cols = dict(outcome=["Y1", "Y2", "Y3"], baseline=["W", "W2"], censoring=["C1", "C2", "C3"])


def q_half(h):
    return np.column_stack([np.full(len(h), 0.3), np.full(len(h), 0.7)])


def q_one(h):
    return np.column_stack([np.zeros(len(h)), np.ones(len(h))])


regs = {
    "t": 1,
    "rule": DynamicRegimen("rule", (lambda h: (h["W"] > 0).astype(int),), rule_kind="known"),
    "q": Stochastic(q_half, "q", density_kind="known"),
    "q1": Stochastic(q_one, "q1", density_kind="known"),
    "rep": (0, 0, 0),
}
res = LTMLE(regs, n_folds=1, **glm).fit(frame, treatment="A1", **cols)
for name in res.estimates:
    print(name, res[name].psi)
try:
    LTMLE({"bad": (0, 1, 1)}, n_folds=1, **glm).fit(frame, treatment="A1", **cols)
except Exception as e:
    print("R9", type(e).__name__, e)
# continuous dose MTP at node 1
rng = np.random.default_rng(5)
frame["D"] = np.round(rng.normal(2 + frame["W"], 1.0), 3)
try:
    r = LTMLE({"s": Shift(0.5, cap=None)}, n_folds=1, density_bins=10, **glm).fit(
        frame, treatment="D", continuous_treatment=["D"], **cols
    )
    for name in r.estimates:
        print(name, r[name].psi)
except Exception as e:
    import traceback

    traceback.print_exc()
