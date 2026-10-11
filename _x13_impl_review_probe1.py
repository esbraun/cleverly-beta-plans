"""X13 impl review probe 1: edge cases of the no-censoring guard."""

import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.longitudinal import LTMLE

assert "beta-x13" in cleverly.__file__, cleverly.__file__
warnings.simplefilter("ignore")


def panel(n=400, seed=0, *, all_censored_at=None, censored_ids_at_2=None):
    rng = np.random.default_rng(seed)
    w = rng.integers(0, 2, n)
    a = rng.binomial(1, 0.3 + 0.4 * w)
    frame = pd.DataFrame({"W": w})
    alive = np.ones(n, dtype=bool)
    observed = np.ones(n, dtype=bool)
    for k in (1, 2, 3):
        in_study = alive & observed
        frame[f"A{k}"] = np.where(in_study, a, np.nan)
        if k == 1:
            stay = np.ones(n)
        elif all_censored_at == k:
            stay = np.zeros(n)
        elif k == 2 and censored_ids_at_2 is not None:
            stay = np.ones(n)
            stay[censored_ids_at_2] = 0.0
        else:
            stay = rng.binomial(1, 0.9, n).astype(float)
        observed = observed & (stay == 1.0)
        frame[f"C{k}"] = np.where(in_study, stay, np.nan)
        y = rng.binomial(1, 0.15 + 0.1 * a, n)
        frame[f"Y{k}"] = np.where(alive & observed, y, np.nan)
        alive = alive & observed & (y == 0)
    return frame


def fit(frame, n_folds=1):
    return LTMLE(
        {"t": 1, "c": 0},
        n_folds=n_folds,
        random_state=3,
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
    ).fit(
        frame,
        outcome=["Y1", "Y2", "Y3"],
        treatment=["A1", "A2", "A3"],
        baseline=["W"],
        censoring=["C1", "C2", "C3"],
    )


def run(tag, thunk):
    try:
        result = thunk()
        mech = result.mechanism
        print(tag, "OK nodes", mech.no_censoring_nodes, "folds", mech.no_censoring_folds)
        print("   psi", {k: round(v.psi, 4) for k, v in result.estimates.items()})
        rep = result.diagnostics.nuisance_models()
        print("   omissions", [(o.role, o.time, o.reason) for o in rep.omissions])
        return result
    except Exception as error:  # noqa: BLE001
        print(tag, "RAISED", type(error).__name__, str(error)[:400])
        return None


case = sys.argv[1] if len(sys.argv) > 1 else "all"
# 1. every at-risk unit censored at the last node (whole sample)
run("all-censored@3 n_folds=1", lambda: fit(panel(all_censored_at=3)))
run("all-censored@2 n_folds=1", lambda: fit(panel(all_censored_at=2)))
# 2. one censored unit at node 2, cross-fitted -> one training fold none; held-out fold has it
run("one-censored@2 n_folds=2", lambda: fit(panel(censored_ids_at_2=[5]), n_folds=2))
run("one-censored@2 n_folds=5", lambda: fit(panel(censored_ids_at_2=[5]), n_folds=5))
# 3. almost all censored at node 2: training fold all censored -> constant 0
n = 400
ids = np.arange(n)
keep = [7]  # one retained unit
cens = np.setdiff1d(ids, keep)
run("all-but-one-censored@2 n_folds=2", lambda: fit(panel(censored_ids_at_2=cens), n_folds=2))
