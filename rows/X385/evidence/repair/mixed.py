"""Compare the same fitted categorical map with and without an untouched dose."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, JointPolicy, ModifiedPolicy, Shift
from cleverly.longitudinal import DynamicRegimen, LTMLE


def run(mixed, training=True):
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
    node = FittedPolicy("f", fit=learn, target="fold_average")
    rule = DynamicRegimen("r", (Shift(0.0, cap=None), node))
    return LTMLE(
        {"r": rule},
        n_folds=5,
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


if __name__ == "__main__":
    for training in (False, True):
        plain, joint = (run(m, training) for m in (False, True))
        print(training, plain.estimate.inference, joint.estimate.inference)
        assert plain.estimate.inference == joint.estimate.inference
