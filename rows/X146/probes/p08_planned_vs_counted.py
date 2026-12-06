"""X146 probe 08: planned_fits against counted learner fits, default library and SuperLearner.

Counts every fit_learner call (outer nuisance fits and Super Learner candidate fits) on point
ATE fits and compares with planned_fits(): total_fits and total_candidate_fits. Plan section 4
calls a count off by more than 2x a major.

Run: python -I p08_planned_vs_counted.py
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.linear_model import LogisticRegression

import cleverly.learners._fitting as fitting
from cleverly import ATE, CausalStudy, PointTreatment, SuperLearner

calls = {"n": 0}
_orig = fitting.note_learner_fit


def counting():
    calls["n"] += 1
    _orig()


fitting.note_learner_fit = counting


def law(n=500, seed=0, missing=False):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 3))
    a = rng.binomial(1, 1 / (1 + np.exp(-0.5 * w[:, 0])))
    y = rng.binomial(1, 1 / (1 + np.exp(-(w[:, 0] + 0.5 * a)))).astype(float)
    observed = (rng.uniform(size=n) >= 0.2).astype(int) if missing else np.ones(n, dtype=int)
    y[observed == 0] = np.nan
    return pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "W3": w[:, 2], "A": a, "Y": y, "R": observed})


def run(label, frame, missingness=None, **kw):
    design = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), missingness=missingness)
    effect = CausalStudy(frame, design=design).identify(ATE(reference=0))
    plan = effect.planned_fits(random_state=3, **kw)
    calls["n"] = 0
    effect.estimate(random_state=3, **kw)
    planned = plan.total_fits + plan.total_candidate_fits
    print(f"[{label}] planned total_fits={plan.total_fits} candidate={plan.total_candidate_fits} sum={planned} exact={plan.exact} counted fit_learner calls={calls['n']} ratio={calls['n'] / planned:.2f}")


if __name__ == "__main__":
    run("default library n_folds=3 learner_folds=2", law(), n_folds=3, learner_folds=2)
    sl = SuperLearner(library=[("cb", CatBoostClassifier(iterations=30, verbose=0, allow_writing_files=False)), ("logit", LogisticRegression())], n_folds=4)
    run("explicit SL(cb, logit, 4 inner) n_folds=3", law(), outcome_learner=sl, treatment_learner=sl, n_folds=3)
    run("default library, missing outcomes", law(missing=True), missingness="R", n_folds=3, learner_folds=2)
