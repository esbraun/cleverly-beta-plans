"""X182 probe 17: where the support label of an LTMLE fit stops as the node count K grows.

A user-shaped wide generator (binary treatment and censoring at each of K nodes, each logistic
in the previous node's covariate and treatment; a binary end-of-study outcome, or a discrete survival event
per node) fitted in sample with censoring, logistic mechanisms and linear outcome regressions (the user guide's
example learners), g_bounds=(1e-4, 1). Two mechanism routes: learned
(logistic treatment and censoring learners) and declared (the generator's own probabilities,
the route the G46 studies use). Records each fit's label, row and reason as read.
Run from a cleverly-tmle checkout: PYTHONPATH=. .venv/bin/python <this file> [n]
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.longitudinal import LTMLE

warnings.simplefilter("ignore")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000


def draw(K: int, n: int, survival: bool, seed: int) -> tuple[pd.DataFrame, dict]:
    rng = np.random.default_rng(seed)
    w = rng.normal(size=n)
    cols: dict[str, np.ndarray] = {"W": w}
    alive = np.ones(n, bool)  # under observation and event free
    l_prev = w
    a_prev = np.zeros(n)
    tp: dict[str, dict] = {}
    cp: dict[str, str] = {}
    for t in range(1, K + 1):
        if t > 1:
            l_t = 0.5 * l_prev + 0.4 * a_prev + rng.normal(size=n)
            cols[f"L{t}"] = np.where(alive, l_t, np.nan)
            l_prev = l_t
        p_a = expit(0.3 * l_prev + 0.3 * a_prev - 0.15)
        a = rng.binomial(1, p_a).astype(float)
        cols[f"A{t}"] = np.where(alive, a, np.nan)
        cols[f"g{t}_1"] = p_a
        cols[f"g{t}_0"] = 1 - p_a
        tp[f"A{t}"] = {0: f"g{t}_0", 1: f"g{t}_1"}
        p_c = expit(3.0 + 0.2 * l_prev - 0.2 * a)  # retention
        c = rng.binomial(1, p_c).astype(float)
        cols[f"C{t}"] = np.where(alive, c, np.nan)
        cols[f"pc{t}"] = p_c
        cp[f"C{t}"] = f"pc{t}"
        alive = alive & (c == 1)
        if survival:
            y = rng.binomial(1, expit(-2.5 + 0.3 * l_prev - 0.5 * a)).astype(float)
            cols[f"Y{t}"] = np.where(alive, y, np.nan)
            alive = alive & (y == 0)
        a_prev = a
    if not survival:
        y = rng.binomial(1, expit(-0.3 + 0.4 * l_prev + 0.5 * a_prev)).astype(float)
        cols["Y"] = np.where(alive, y, np.nan)
    frame = pd.DataFrame(cols)
    roles = {
        "outcome": [f"Y{t}" for t in range(1, K + 1)] if survival else "Y",
        "treatment": [f"A{t}" for t in range(1, K + 1)],
        "baseline": ["W"],
        "time_varying": [[]] + [[f"L{t}"] for t in range(2, K + 1)],
        "censoring": [f"C{t}" for t in range(1, K + 1)],
    }
    return frame, {"roles": roles, "tp": tp, "cp": cp}


def run(K: int, survival: bool, route: str) -> tuple[str, str, str]:
    frame, spec = draw(K, N, survival, seed=17 + K)
    lr = lambda: LogisticRegression(max_iter=1000)
    model = LTMLE(
        {"always": 1, "never": 0},
        reference="never",
        outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(),
        treatment_learner=lr(),
        censoring_learner=lr(),
        n_folds=1,
        g_bounds=(1e-4, 1),
        random_state=0,
    )
    extra = {}
    if route == "declared":
        extra = {"treatment_probabilities": spec["tp"], "censoring_probabilities": spec["cp"]}
    try:
        result = model.fit(frame, **spec["roles"], **extra)
    except Exception as error:  # noqa: BLE001
        return "raised", type(error).__name__, str(error)[:300]
    labels = {}
    for name in result.estimates:
        s = result[name].support
        labels[name] = (s.label, s.row)
    first = next(iter(result.estimates))
    s = result[first].support
    return s.label, str(s.row), " ".join(str(s.reason).split())[:400] + f" | all: {labels}"


if __name__ == "__main__":
    print("kind,K,route,label,row,reason")
    for survival, ks in ((False, (3, 4, 5, 6, 8)), (True, (3, 5, 6, 7, 8))):
        for K in ks:
            for route in ("learned", "declared"):
                label, row, reason = run(K, survival, route)
                kind = "survival" if survival else "end_of_study"
                print(f'{kind},{K},{route},{label},{row},"{reason}"', flush=True)
