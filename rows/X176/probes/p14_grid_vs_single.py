"""X176 probe p14: a grid call equals the single-value calls, row by row (T11).

Marginal bounds (binary and continuous outcome, grid (1, 1.5, 2, 3) against each Gamma alone)
and the missingness tilt (grid (-1, 0, 0.5, 1, 1.5) against each gamma alone, ATE and RR), on
the p05 law (binary, about 25% missing) at n = 2,000 with GLMs; the continuous law replaces Y
with a Gaussian outcome and no missingness. Free functions, so no facade cache is involved.
Prints the largest absolute difference over every printed column.
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly import sensitivity as sens

warnings.simplefilter("ignore")
ex = lambda x: 1 / (1 + np.exp(-x))
rng = np.random.default_rng(1414)
n = 2000
w = rng.standard_normal((n, 2))
a = rng.binomial(1, ex(0.4 * w[:, 0]))
q = ex(-0.3 + 0.8 * a + 0.6 * w[:, 0] - 0.4 * w[:, 1])
obs = rng.binomial(1, ex(1 + 0.5 * w[:, 1] - 0.3 * a))
yb = rng.binomial(1, q).astype(float)
ym = np.where(obs == 1, yb, np.nan)
yc = 0.5 * a + w[:, 0] - 0.5 * w[:, 1] + rng.standard_normal(n)


def frame(df):
    return df.to_pandas() if hasattr(df, "to_pandas") else df


def fit(y, missing, binary, ests):
    df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y})
    kw = dict(outcome="Y", treatment="A", adjustment=("W1", "W2"))
    learners = dict(outcome_learner=LogisticRegression() if binary else LinearRegression(),
                    treatment_learner=LogisticRegression())
    if missing:
        df["R"] = obs
        kw["missingness"] = "R"
        learners["missingness_learner"] = LogisticRegression()
    study = cleverly.CausalStudy(df, design=cleverly.PointTreatment(**kw))
    if not binary:
        learners["q_bounds"] = (float(np.min(y)) - 1, float(np.max(y)) + 1)
    return study.estimate(*ests, random_state=3, **learners)


def compare(grid_frame, single_frames, key):
    g = frame(grid_frame).reset_index(drop=True)
    s = pd.concat([frame(f) for f in single_frames], ignore_index=True)
    cols = [c for c in g.columns if pd.api.types.is_numeric_dtype(g[c])]
    g = g.sort_values(key).reset_index(drop=True)
    s = s.sort_values(key).reset_index(drop=True)
    assert len(g) == len(s), (len(g), len(s))
    return max(float(np.nanmax(np.abs(g[c].to_numpy(float) - s[c].to_numpy(float)))) for c in cols), cols


for label, y, binary in (("binary", yb, True), ("continuous", yc, False)):
    res = fit(y, False, binary, [cleverly.ATE()])
    grid = (1.0, 1.5, 2.0, 3.0)
    whole = sens.marginal_sensitivity_bounds(res, gamma=grid)
    singles = [sens.marginal_sensitivity_bounds(res, gamma=(g,)) for g in grid]
    diff, cols = compare(whole.to_frame(), [s.to_frame() for s in singles], ["gamma"])
    print(f"marginal {label}: grid vs single max |diff| = {diff:.3g} over {len(cols)} numeric columns")

from cleverly.estimators import TMLE

df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": ym, "R": obs})
res = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
           missingness_learner=LogisticRegression(), random_state=3, estimands=("ate", "rr")).fit(
    df, outcome="Y", treatment="A", covariates=["W1", "W2"], delta="R").single()
grid = (-1.0, 0.0, 0.5, 1.0, 1.5)
for est in ("ate", "rr"):
    whole = sens.missingness_tilt(res, gamma=grid, estimands=[est])
    singles = [sens.missingness_tilt(res, gamma=(g,), estimands=[est]) for g in grid]
    diff, cols = compare(whole.to_frame(), [s.to_frame() for s in singles], ["gamma"])
    print(f"tilt {est}: grid vs single max |diff| = {diff:.3g} over {len(cols)} numeric columns")
