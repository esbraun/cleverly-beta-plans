"""A fitted randomized dose policy whose probabilities or branches differ by fold.

Prints each estimate minus the mean of Y. The known values are in the first line of the output.
"""

import warnings

warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from cleverly.interventions import FittedPolicy, ModifiedPolicy, Randomizer
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
from sklearn.linear_model import LinearRegression, LogisticRegression

rng = np.random.default_rng(1)
n = 4000
W = rng.normal(size=n)
A = rng.binomial(1, 0.5, n)
D = W * 0.3 + rng.normal(size=n)
Y = D + 0.2 * W + rng.normal(size=n) * 0.3
f = pd.DataFrame({"W": W, "A": A, "D": D, "Y": Y})
from cleverly.interventions import Piece


def up(c):
    return (
        Piece(
            -np.inf,
            np.inf,
            lambda a, h: a + c,
            lambda b, h: b - c,
            lambda b, h: np.ones_like(b),
        ),
    )


def pol(ps):
    return ModifiedPolicy(
        "r",
        pieces={0: up(0.0), 1: up(1.0)},
        randomizer=Randomizer((0, 1), ps),
        policy_kind="known",
    )


keep = ModifiedPolicy("k", pieces=up(0.0), policy_kind="known")


def alt(*p):
    it = iter(p)
    return FittedPolicy("alt", fit=lambda fr: next(it), target="fold_average")


one = ModifiedPolicy("k", apply=lambda a, h: np.asarray(a), policy_kind="known")
cases = {
    "probs .9/.1 all": [pol((0.1, 0.9))] * 4,
    "probs vary .1,.9 first .9": [pol((0.1, 0.9)), pol((0.9, 0.1))] * 2,
    "first .1": [pol((0.9, 0.1)), pol((0.1, 0.9))] * 2,
    "counts vary, 1 branch first": [keep, pol((0.1, 0.9))] * 2,
    "counts vary, 2 first": [pol((0.1, 0.9)), keep] * 2,
}
print("mean Y %.3f; truth: all +.9; vary +.5; counts +.45" % Y.mean())
for ratio in ("classifier", "density"):
    for nm, ps in cases.items():
        for E in (LTMLE, SDR):
            try:
                r = E(
                    [DynamicRegimen("q", (one, alt(*ps)))],
                    outcome_learner=LinearRegression(),
                    pseudo_learner=LinearRegression(),
                    treatment_learner=LogisticRegression(max_iter=500),
                    n_folds=4,
                    random_state=0,
                    simultaneous=False,
                    q_bounds=(-12, 12),
                    ratio=ratio,
                ).fit(
                    f,
                    outcome="Y",
                    treatment=["A", "D"],
                    continuous_treatment=["D"],
                    baseline=["W"],
                    time_varying=[[], []],
                )
                e = next(iter(r.estimates.values()))
                print(
                    ratio,
                    nm,
                    E.__name__,
                    "%.3f se %.4f" % (e.psi - Y.mean(), e.std_error),
                )
            except Exception as x:
                print(ratio, nm, E.__name__, type(x).__name__, str(x)[:260])
