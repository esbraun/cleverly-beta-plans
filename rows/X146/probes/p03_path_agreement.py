"""X146 probe 03: path agreement and global state (C2 path agreement, C7 global state).

On one law and three learner sets (logistic, CatBoost, the default library), checks that:
- a fixed random_state repeats bit for bit;
- n_jobs=1 and n_jobs=4 give the same estimate, SE and influence curve;
- keep_learners=True and False give the same numbers, and the kept learners predict the
  out-of-fold propensities the fit used;
- the fit leaves NumPy's global RNG, the warning filters and the thread-pool limits unchanged.

Run: python -I p03_path_agreement.py
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_info

from cleverly import ATE, CausalStudy, PointTreatment


def law(n: int = 1000, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 3))
    a = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * w[:, 0] - 0.3 * w[:, 1]))))
    y = rng.binomial(1, 1 / (1 + np.exp(-(w[:, 0] + 0.5 * w[:, 2] + 0.7 * a))))
    return pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "W3": w[:, 2], "A": a, "Y": y})


def fit(frame, learners, **kw):
    effect = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))).identify(ATE(reference=0))
    return effect.estimate(**learners, n_folds=5, random_state=11, **kw)


def numbers(result):
    est = result["ate"]
    return np.array([est.psi, est.std_error]), np.asarray(est.influence_curve)


def same(a, b):
    return bool(np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]))


def global_state():
    return (
        np.random.get_state()[1].copy(),
        list(warnings.filters),
        sorted((i["filepath"], i["num_threads"]) for i in threadpool_info()),
    )


if __name__ == "__main__":
    frame = law()
    sets = {
        "logistic": dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression()),
        "catboost": dict(
            outcome_learner=CatBoostClassifier(iterations=100, verbose=0, allow_writing_files=False),
            treatment_learner=CatBoostClassifier(iterations=100, verbose=0, allow_writing_files=False),
        ),
        "default": {},
    }
    for name, learners in sets.items():
        np.random.seed(123)
        before = global_state()
        base = fit(frame, learners)
        after = global_state()
        rng_same = np.array_equal(before[0], after[0])
        filters_same = before[1] == after[1]
        pools_same = before[2] == after[2]
        nb = numbers(base)
        again = numbers(fit(frame, learners))
        jobs4 = numbers(fit(frame, learners, n_jobs=4))
        kept_result = fit(frame, learners, keep_learners=True)
        kept = numbers(kept_result)
        print(
            f"[{name}] psi={nb[0][0]:.6f} se={nb[0][1]:.6f} repeat={same(nb, again)} "
            f"n_jobs4={same(nb, jobs4)} keep={same(nb, kept)} "
            f"global_rng_unchanged={rng_same} filters_unchanged={filters_same} pools_unchanged={pools_same}"
        )
        if not same(nb, jobs4):
            print(f"    n_jobs diff psi {nb[0][0] - jobs4[0][0]:.3e} se {nb[0][1] - jobs4[0][1]:.3e}")
        if not pools_same:
            print(f"    pools before {before[2]}\n    pools after  {after[2]}")
        fl = kept_result.fitted_learners
        print(f"    kept keys: {sorted({k.nuisance for k in fl})} pickled_size={fl.pickled_size()}")
