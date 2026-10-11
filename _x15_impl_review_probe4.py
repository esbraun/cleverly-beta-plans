"""X15 implementation review probe 4: TimeToEvent container with a declared baseline mechanism,
and the support preflight on a declared node."""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.longitudinal import LTMLE, LongitudinalData

warnings.simplefilter("ignore")

rng = np.random.default_rng(1)
n = 1500
w = rng.binomial(1, 0.5, n).astype(float)
g1 = np.where(w == 1, 0.7, 0.3)
a = rng.binomial(1, g1).astype(float)
hazard = expit(-1.5 + 0.8 * w - 0.7 * a)
t_event = rng.geometric(hazard).astype(float)
t_cens = rng.geometric(0.1, n).astype(float)
time = np.minimum(np.minimum(t_event, t_cens), 3.0)
event = ((t_event <= t_cens) & (t_event <= 3.0)).astype(int)
frame = pd.DataFrame({"W": w, "A": a, "time": time, "event": event, "p1": g1})

print("--- TimeToEvent container + known baseline mechanism (array (n,1))")
try:
    data = LongitudinalData.from_time_to_event(
        frame, time="time", event="event", treatment="A", baseline=["W"], grid=(1.0, 2.0, 3.0)
    )
    print("n_decisions", data.n_decisions, "n_times", data.n_times, "cens", data.censoring_names)
    for learner in ("known", "estimated_prior"):
        kw = {"treatment_probabilities": g1.reshape(-1, 1)} if learner == "known" else {}
        res = LTMLE(
            {"a0": 0, "a1": 1},
            n_folds=1,
            random_state=0,
            outcome_learner=LogisticRegression(max_iter=1000),
            pseudo_learner=LinearRegression(),
            treatment_learner=DummyClassifier(strategy="prior"),
            censoring_learner=LogisticRegression(max_iter=1000),
        ).fit(data, **kw)
        print(learner, {k: round(res[k].psi, 5) for k in list(res)[:4]})
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()

print("--- support preflight on a declared 3-level node 2 under cross-fitting")
rng = np.random.default_rng(2)
n = 600
l0 = rng.binomial(1, 0.5, n).astype(float)
a1 = rng.binomial(1, 0.5, n).astype(float)
l1 = rng.binomial(1, 0.5, n).astype(float)
p2 = np.tile([0.497, 0.497, 0.006], (n, 1))
a2 = np.array([rng.choice(3, p=row) for row in p2]).astype(float)
a2[:] = np.where(a2 == 2, 0, a2)
a2[0] = 2.0  # exactly one unit took the rare arm
y = rng.binomial(1, expit(-0.3 + 0.5 * a1 + 0.3 * a2 + 0.4 * l1)).astype(float)
fr = pd.DataFrame(
    {"L0": l0, "A1": a1, "L1": l1, "A2": a2, "Y": y, "g1_0": 0.5, "g1_1": 0.5, "q0": p2[:, 0], "q1": p2[:, 1], "q2": p2[:, 2]}
)
try:
    res = LTMLE(
        {"a": (1, 1), "b": (0, 0)},
        n_folds=3,
        random_state=0,
        outcome_learner=LogisticRegression(max_iter=1000),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        g_bounds=(0.001, 1.0),
    ).fit(
        fr,
        outcome="Y",
        treatment=["A1", "A2"],
        baseline=["L0"],
        time_varying=[[], ["L1"]],
        treatment_probabilities={"A1": {0.0: "g1_0", 1.0: "g1_1"}, "A2": {0.0: "q0", 1.0: "q1", 2.0: "q2"}},
    )
    print("OK", {k: round(res[k].psi, 4) for k in res})
except Exception as exc:  # noqa: BLE001
    print("RAISED", type(exc).__name__, str(exc)[:400])
