from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd() / "src").as_posix())
"""Compare the same fitted categorical map with and without an untouched dose."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, JointPolicy, ModifiedPolicy, Shift
from cleverly.longitudinal import DynamicRegimen, LTMLE


def run(mixed, training=True, repeats=1):
    def learn(frame):
        seen = np.asarray(frame["W"])

        def apply(a, h):
            return np.where(np.isin(h["W"], seen) == training, 0, a)

        p = ModifiedPolicy("p", apply=apply, policy_kind="known")
        return JointPolicy("j", {"B": p}, policy_kind="known") if mixed else p

    g = np.random.default_rng(385)
    a, b = g.integers(2, size=(2, 400))
    d = pd.DataFrame(
        dict(
            A=a,
            B=b,
            W=g.random(400),
            D=g.normal(size=400),
            Y=np.where(a, 0.0, g.normal(size=400)),
        )
    )
    node = learn(d)
    rule = DynamicRegimen("r", (Shift(0.0, cap=None), node))
    return LTMLE(
        {"r": rule},
        n_folds=5, repeats=repeats,
        random_state=0,
        q_bounds=(-10, 10),
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(),
    ).fit(
        d,
        outcome="Y",
        treatment=["A", ["B", "D"] if mixed else "B"],
        continuous_treatment=["D"] if mixed else [],
        baseline=["W"],
        time_varying=[[], []],
    )


from unittest.mock import patch
from cleverly.learners.crossfit import Folds
from cleverly.longitudinal.sequential import scored_rows

for training in (False, True):
    for repeats in (1, 2):
        r = run(True, training, repeats)
        e = r.estimate
        print("fixed", training, repeats, e.psi, e.plugin_std_error, e.inference)
from runpy import run_path
run_path(str(Path(__file__).parents[1] / "repair/folds.py"))
