import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.interventions import ModifiedPolicy, Piece, Randomizer, Scale, Shift
from cleverly.longitudinal import LTMLE, DynamicRegimen

warnings.simplefilter("ignore")
rng = np.random.default_rng(0)
n = 1500
W = rng.normal(size=n)
A1 = rng.normal(W, 1.0)
L2 = rng.binomial(1, 1 / (1 + np.exp(-0.5 * A1)))
A2 = rng.normal(0.5 * A1 + L2, 1.0)
Y = rng.binomial(1, 1 / (1 + np.exp(-(0.3 * A1 + 0.3 * A2 + L2 + 0.2 * W - 0.5))))
frame = pd.DataFrame({"W": W, "A1": A1, "L2": L2, "A2": A2, "Y": Y})

INF = np.inf
regimens = {
    "natural": Shift(0.0, cap=None),
    "+0.5": Shift(0.5, cap=None),
    "x1.2 at 2": DynamicRegimen("x1.2 at 2", (Shift(0.0, cap=None), Scale(1.2, cap=None))),
    "random": ModifiedPolicy(
        "random",
        pieces={
            "up": (Piece(-INF, INF, lambda a, h: a + 1.0, lambda b, h: b - 1.0, lambda b, h: 1.0),),
            "stay": (Piece(-INF, INF),),
        },
        randomizer=Randomizer(("up", "stay"), (0.25, 0.75)),
        policy_kind="known",
    ),
}
for n_folds, ratio in ((1, "density"), (3, "density"), (1, "classifier")):
    result = LTMLE(
        regimens,
        outcome_learner=LogisticRegression(max_iter=1000),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        n_folds=n_folds,
        random_state=1,
        density_bins=10,
        ratio=ratio,
        simultaneous=False,
    ).fit(
        frame,
        outcome="Y",
        treatment=["A1", "A2"],
        baseline=["W"],
        time_varying=[[], ["L2"]],
        continuous_treatment=["A1", "A2"],
    )
    print(n_folds, ratio, {k: round(v.psi, 4) for k, v in result.estimates.items()})
print("mean Y", Y.mean())
