"""Run in a fresh BASE interpreter. The fitted fold can differ from its declaration."""

import inject

inject.install()
import cleverly

print(cleverly.__file__)
import numpy as np
import pandas as pd
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression, LogisticRegression
from tests.studies.fold_floor import few_folds_allowed


@few_folds_allowed()
def test_mixed(delta, fitted, alone):
    """A fitted policy is read as the policy that each fold got, on a dose alone or with B."""
    from cleverly.interventions import FittedPolicy, JointPolicy, Shift

    j = Shift(delta, cap=None)
    if not alone:
        j = JointPolicy("j", components={"D": j}, policy_kind="known")
    # One fold in two moves the dose, which is enough.
    still = Shift(0.0, cap=None)
    if not alone:
        still = JointPolicy("j", components={"D": still}, policy_kind="known")
    choices = iter([still, j])
    node = (
        FittedPolicy("f", fit=lambda _: next(choices), target="fold_average")
        if fitted
        else j
    )
    rule = DynamicRegimen("r", (Shift(0.0, cap=None), node))
    g = np.random.default_rng(385)
    a, b = g.integers(2, size=(2, 400))
    w = g.random(400)
    d = pd.DataFrame(
        {
            "A": a,
            "B": b,
            "W": w,
            "D": g.normal(size=400),
            "Y": np.where(a, 0.0, g.normal(size=400)),
        }
    )
    r = LTMLE(
        {"r": rule},
        n_folds=2 if fitted else 1,
        random_state=0,
        q_bounds=(-10, 10),
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(),
    ).fit(
        d,
        outcome="Y",
        treatment=[["A"], ["D"] if alone else ["B", "D"]],
        continuous_treatment=["D"],
        baseline=["W"],
        time_varying=[[], []],
    )
    assert r.estimate.supplies_inference == (delta == 0)


if __name__ == "__main__":
    for alone in (False, True):
        for fitted in (False, True):
            for delta in (0.0, 0.1):
                test_mixed(delta, fitted, alone)
                print("PASS", "dose" if alone else "mixed", fitted, delta)
