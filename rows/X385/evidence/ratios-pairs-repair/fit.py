"""Confirm the one-follower example with a public fit and both references."""

from unittest.mock import patch

import numpy as np
import pandas as pd
from cleverly.longitudinal import LTMLE, DynamicRegimen
from search import X, Z, check
from sklearn.dummy import DummyClassifier, DummyRegressor

i = np.arange(240)
s = np.minimum(i // 20, 4)
a = i % 2
xa = (s < 2) == (a == 1)
rare = xa & (s < 3)
b = np.where(rare, s == 1, i // 2 % 2)
b[1] = 1
prob = np.where(rare, np.where(s == 1, 0.95, 0.05), 0.5)
y = np.where(s == 4, (i - 80) < 8, ~rare & (b == 0) & (i // 4 % 5 == 0))
data = pd.DataFrame({"S": s, "A": a, "B": b, "Y": y.astype(int)})


def plan(name, paths):
    rules = np.array([list(p) for p in paths], int)
    return DynamicRegimen(
        name,
        (
            lambda h: rules[h["S"].astype(int), 0],
            lambda h: rules[h["S"].astype(int), 1],
        ),
        rule_kind="known",
    )


def fit(ref):
    return LTMLE(
        {"x": plan("x", X), "z": plan("z", Z)},
        reference=ref,
        n_folds=1,
        random_state=912387701,
        outcome_learner=DummyClassifier(),
        pseudo_learner=DummyRegressor(),
        simultaneous=False,
    ).fit(
        data,
        treatment=["A", "B"],
        baseline=["S"],
        outcome="Y",
        treatment_probabilities=np.column_stack([np.full(len(i), 0.5), prob]),
    )


def difference(result):
    (e,) = [v for k, v in result.estimates.items() if k.startswith("ate_")]
    assert e._restored
    return e


for ref in ("z", "x"):
    r = fit(ref)
    x, z = (r.estimates[f"ey_regimen[{k}]"] for k in ("x", "z"))
    assert len(x._level_hits) == 1 and not z._level_hits
    if ref == "z":
        # The two positive reaches coincide. No last group, shared payment
        # or other positive payment. Only the scalar maximum is needed.
        proposed = check(x._record, z._record)
    e = difference(r)
    with patch("cleverly.inference.influence.hidden_variance", return_value=proposed):
        trial = difference(fit(ref))
        ci = trial.ci
        assert np.isclose(trial._added, proposed) and e.psi == trial.psi
    truth = (1 if ref == "z" else -1) * 60 * (0.9 - 0.2) / 240
    print(
        e.name,
        "point",
        round(e.psi, 9),
        "truth",
        truth,
        "base",
        np.round(e.ci, 9),
        "proposed",
        np.round(ci, 9),
    )
    assert e.ci[0] < truth < e.ci[1] and not ci[0] <= truth <= ci[1]
