"""X15 one-off: dump default-path (estimated g) fits for an exact pre/post comparison.

Usage: python _x15_bitid.py <pickle> [compare]
Run from the X15 worktree with its own venv.
"""

import pickle
import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

warnings.simplefilter("ignore")
import cleverly  # noqa: E402
from cleverly.estimators import CTMLE, DRTMLE, TMLE  # noqa: E402
from cleverly.datasets import make_longitudinal, make_longitudinal_survival  # noqa: E402
from cleverly.interventions import Incremental  # noqa: E402
from cleverly.interventions.learned import LearnedRule  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402


def frame(n=400, seed=7, arms=2, missing=False):
    rng = np.random.default_rng(seed)
    w1 = rng.normal(size=n)
    w2 = rng.binomial(1, 0.5, size=n).astype(float)
    w3 = rng.uniform(-1, 1, size=n)
    if arms == 2:
        g = np.where(w2 == 1, 0.7, 0.25)
        a = rng.binomial(1, g).astype(float)
    else:
        p = np.where(w2[:, None] == 1, [0.4, 0.4, 0.2], [0.2, 0.3, 0.5])
        a = np.array([rng.choice(3, p=row) for row in p]).astype(float)
    eta = -0.5 + 0.8 * a + 0.9 * w1 - 0.6 * w1**2 + 0.5 * w2 + 0.8 * a * w2 + 0.7 * a * w3
    y = rng.binomial(1, 1 / (1 + np.exp(-eta))).astype(float)
    out = pd.DataFrame({"W1": w1, "W2": w2, "W3": w3, "A": a, "Y": y})
    if missing:
        d = rng.binomial(1, 1 / (1 + np.exp(-(1.0 + 0.4 * w1)))).astype(float)
        out["Delta"] = d
        out.loc[d == 0, "Y"] = np.nan
    out["wt"] = 1.0 + 0.5 * (w1 > 0)
    return out


ROLES = {"outcome": "Y", "treatment": "A", "covariates": ["W1", "W2", "W3"]}


def learners(**extra):
    base = {
        "outcome_learner": LogisticRegression(max_iter=1000),
        "treatment_learner": LogisticRegression(max_iter=1000),
        "random_state": 1,
        "simultaneous": False,
    }
    base.update(extra)
    return base


def dr(**extra):
    base = learners(**extra)
    base.setdefault("reduced_outcome_learner", LinearRegression())
    base.setdefault("reduced_treatment_learner", LogisticRegression(max_iter=1000))
    return base


F2 = frame()
F3 = frame(arms=3, seed=8)
FM = frame(missing=True, seed=9)
FM["A"] = np.random.default_rng(3).binomial(1, 0.5, size=len(FM)).astype(float)


def point(result):
    return {k: (float(e.psi), np.asarray(e.influence_curve).copy()) for k, e in result.estimates.items()}


BUILDS = {
    "tmle_in_sample": lambda: TMLE(cross_fit=False, **learners()).fit(F2, **ROLES).single(),
    "tmle_cv_pooled": lambda: TMLE(n_folds=5, **learners()).fit(F2, **ROLES).single(),
    "tmle_cv_fold": lambda: TMLE(n_folds=5, targeting_scheme="fold", **learners()).fit(F2, **ROLES).single(),
    "tmle_cv_eval": lambda: TMLE(n_folds=5, cv_evaluation=True, estimands=("ate", "att", "atc"), **learners()).fit(F2, **ROLES).single(),
    "tmle_three_arm": lambda: TMLE(cross_fit=False, **learners()).fit(F3, **ROLES).single(),
    "tmle_weighted": lambda: TMLE(cross_fit=False, **learners()).fit(F2, weights="wt", **ROLES).single(),
    "tmle_delta": lambda: TMLE(cross_fit=False, missingness_learner=LogisticRegression(max_iter=1000), **learners()).fit(FM, delta="Delta", **ROLES).single(),
    "tmle_incremental": lambda: TMLE(cross_fit=False, incremental=[Incremental(2.0)], **learners()).fit(F2, **ROLES).single(),
    "tmle_bootstrap": lambda: TMLE(cross_fit=False, n_bootstrap=10, estimands=("ate",), **learners()).fit(F2, **ROLES).single(),
    "tmle_learned_rule": lambda: TMLE(n_folds=5, cv_evaluation=True, learned_rule=LearnedRule(), **learners()).fit(F2, **ROLES).single(),
    "ctmle": lambda: CTMLE(cross_fit=False, estimands=("ate",), **learners()).fit(F2, **ROLES).single(),
}
for guard in [(), ("g",), ("Q",), ("Q", "g")]:
    for reduction in ("univariate", "bivariate"):
        BUILDS[f"drtmle_{''.join(guard) or 'none'}_{reduction}"] = (
            lambda guard=guard, reduction=reduction: DRTMLE(
                cross_fit=False, guard=guard, reduction=reduction, estimands=("ey0", "ey1", "ate"), **dr()
            ).fit(F2, **ROLES).single()
        )
BUILDS["drtmle_cv"] = lambda: DRTMLE(n_folds=5, estimands=("ate",), **dr()).fit(F2, **ROLES).single()
BUILDS["drtmle_nested"] = lambda: DRTMLE(n_folds=3, reduced_crossfit="nested", estimands=("ate",), **dr()).fit(F2, **ROLES).single()
BUILDS["drtmle_delta_randomized"] = lambda: DRTMLE(
    cross_fit=False, randomized=True, estimands=("ate",), missingness_learner=LogisticRegression(max_iter=1000), **dr()
).fit(FM, delta="Delta", **ROLES).single()
BUILDS["drtmle_delta_known"] = lambda: DRTMLE(
    cross_fit=False, estimands=("ate",), missingness_learner=LogisticRegression(max_iter=1000), **dr()
).fit(FM, delta="Delta", treatment_probabilities=np.full(len(FM), 0.5), **ROLES).single()

COLUMNS = {
    "outcome": "Y",
    "treatment": ["A1", "A2"],
    "baseline": ["W1", "W2"],
    "time_varying": [[], ["L2"]],
    "censoring": ["C1", "C2"],
}


def ltmle(**extra):
    base = {
        "n_folds": 1,
        "random_state": 3,
        "outcome_learner": LinearRegression(),
        "treatment_learner": LogisticRegression(max_iter=1000),
        "censoring_learner": LogisticRegression(max_iter=1000),
        "simultaneous": False,
    }
    base.update(extra)
    return LTMLE({"always": 1, "never": 0}, **base)


def ltmle_point(result):
    return {k: (float(e.psi), np.asarray(e.influence_curve).copy()) for k, e in result.items()}


LONG = make_longitudinal(n=400, seed=0)[0]
SURV = make_longitudinal_survival(n=400, seed=0)[0]
BUILDS["ltmle_in_sample"] = lambda: ltmle().fit(LONG, **COLUMNS)
BUILDS["ltmle_cv"] = lambda: ltmle(n_folds=3).fit(LONG, **COLUMNS)
BUILDS["ltmle_survival"] = lambda: ltmle().fit(SURV, **{**COLUMNS, "outcome": ["Y1", "Y2"]})

out = {}
for name, build in BUILDS.items():
    result = build()
    out[name] = ltmle_point(result) if name.startswith("ltmle") else point(result)

path = sys.argv[1]
if len(sys.argv) > 2 and sys.argv[2] == "compare":
    before = pickle.load(open(path, "rb"))
    worst = 0.0
    for name in before:
        b, a = before[name], out[name]
        assert set(b) == set(a), (name, set(b) ^ set(a))
        local = 0.0
        for key, (psi, ic) in b.items():
            local = max(local, abs(psi - a[key][0]), float(np.max(np.abs(ic - a[key][1]))))
        worst = max(worst, local)
        print(name, "max abs diff", local)
    print("MAX ABS DIFF", worst, cleverly.__file__)
else:
    pickle.dump(out, open(path, "wb"))
    print("wrote", path, len(out), "fits", cleverly.__file__)
