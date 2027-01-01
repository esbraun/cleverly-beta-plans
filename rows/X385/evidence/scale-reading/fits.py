"""Run from each library root with its src and root on PYTHONPATH."""

from pathlib import Path

import cleverly
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.interventions import Stochastic
from cleverly.learners import GLM
from cleverly.longitudinal import DynamicRegimen, LTMLE, SequentialGComputation
from cleverly.longitudinal import sequential as seq
from tests.unit.test_constant_arm_any_outcome import frame, settings


assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()


def show(name, result):
    data = result.data
    f = next(f for f in result.fits.values() if f.regimen.label in ("never", "s"))
    step = f.steps[0]
    y = data.outcome_at(1)
    obs = data.uncensored_through(1) & (data.weights > 0)
    rows = obs & step.trained_on & (step.clever != 0)
    scored = seq.scored_rows(data, f) if hasattr(seq, "scored_rows") else rows
    if not name.startswith("stack"):
        assert np.array_equal(scored, rows)
    if len(result.estimates) == 3:
        assert list(result.estimates) == [
            "ey_regimen[always]",
            "ey_regimen[never]",
            "ate_regimen[always vs never]",
        ]
    print(
        name,
        data.family,
        obs.sum(),
        abs(y[obs]).max(),
        scored.sum(),
        np.ptp(y[scored]),
        seq.constant_last_outcome(data, f),
        getattr(f, "_level_hits", ()),
        *[
            f"{e.inference}/{int(e.supplies_inference)}"
            for e in result.estimates.values()
        ],
    )


for case, gap in [
    ("small", 1e-15),
    ("medium", 1e-13),
    ("big", 1e-10),
    ("large", 1e-13),
    ("weight0", 1e-13),
    ("censor", 1e-13),
    ("positive", 1e-13),
    ("binary", 0),
    ("zero", 0),
    ("flat", 0),
]:
    d = frame(0.0)
    d.Y = np.where(d.A, 0.9 + 0.1 * d.V, gap * (1 + (d.W > 0)))
    opts = {}
    if case in ("zero", "binary"):
        d.Y = 0.0
        opts["family"] = "gaussian" if case == "zero" else "auto"
    if case in ("large", "weight0", "censor", "positive"):
        idx = d.index[d.A == 1][::10]
        d.loc[idx, "Y"] = 90.0
        if case == "censor":
            d["C"] = 1
            d.loc[idx, "C"] = 0
            d.loc[idx, "Y"] = np.nan
            opts["censoring"] = ["C"]
        if case in ("weight0", "positive"):
            d["wt"] = 1.0
            d.loc[idx, "wt"] = 0 if case == "weight0" else 0.01
            opts["weights"] = "wt"
    result = LTMLE(
        {"always": 1, "never": 0},
        reference="never",
        n_folds=5,
        censoring_learner=LogisticRegression(),
        **settings(binary=case == "binary"),
    ).fit(d, outcome="Y", treatment=["A"], baseline=["W", "V"], **opts)
    show(case, result)

# As in test_stacked, the (1, 0) cell has zero final multiplier.
a, w = np.repeat([[0, 0], [0, 1], [1, 0], [1, 1]], [150, 50, 50, 150], axis=0).T
plan = Stochastic(
    lambda h: np.tile([0.75, 0.25], (len(h["W"]), 1)), "s", density_kind="known"
)
d = pd.DataFrame({"A": a, "W": w, "Y": np.where((a == 1) & (w == 0), 10.0, 2.0)})
for label, gap in [("stack", 0.0), ("stack-noise", 1e-14), ("stack-both", 1e-14)]:
    d.loc[0, "Y"] = 2.0 + gap
    d.loc[250, "Y"] = 2.0 + (gap if label == "stack-both" else 0.0)
    result = SequentialGComputation(
        {"s": DynamicRegimen("s", (plan,))},
        outcome_learner=GLM(family="gaussian"),
        q_bounds=(-100, 2000),
        random_state=0,
    ).fit(d, outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
    show(label, result)
