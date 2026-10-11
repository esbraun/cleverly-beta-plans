"""X27 impl review: bit-identity of learned-mechanism cross-fitted fits, base vs HEAD.

Usage: python _x27rev_bits.py <worktree> record|compare
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

WT = Path(sys.argv[1])
sys.path.insert(0, str(WT))
sys.path.insert(0, str(WT / "src"))
import cleverly  # noqa: E402

assert str(WT).replace("/", "\\").lower() in cleverly.__file__.lower(), cleverly.__file__
print("cleverly from", cleverly.__file__)

from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

from cleverly.datasets import make_longitudinal, make_longitudinal_survival  # noqa: E402
from cleverly.learners import SuperLearner  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402

OUT = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x27rev_bits")
SHARED = {
    "treatment": ("A1", "A2"),
    "baseline": ("W1", "W2"),
    "time_varying": ((), ("L2",)),
    "censoring": ("C1", "C2"),
}


def arrays(result):
    out = {}
    for i, fit in enumerate(result.fits.values()):
        out[f"f{i}/psi"] = np.asarray(fit.psi_scaled)
        out[f"f{i}/ic"] = np.asarray(fit.influence_curve_scaled)
        out[f"f{i}/cum"] = np.asarray(fit.cumulative)
        out[f"f{i}/cumu"] = np.asarray(fit.cumulative_unbounded)
        for s in fit.steps:
            for name in ("initial", "targeted", "clever", "pseudo_outcome"):
                out[f"f{i}/t{s.time}/{name}"] = np.asarray(getattr(s, name))
    m = result.mechanism
    for t, d in enumerate(m.treatment):
        for k, v in d.items():
            out[f"mech/tr/{t}/{k}"] = np.asarray(v)
    for t, d in enumerate(m.censoring):
        for k, v in d.items():
            out[f"mech/ce/{t}/{k}"] = np.asarray(v)
    for t, v in enumerate(m.treatment_observed):
        out[f"mech/tro/{t}"] = np.asarray(v)
    return out


def subjects():
    frame, _ = make_longitudinal(n=800, seed=11)
    sl = SuperLearner([LogisticRegression(max_iter=1000), LogisticRegression(C=0.1, max_iter=1000)], n_folds=2, random_state=0)
    yield "learned", lambda: LTMLE(
        {"always": 1, "never": 0, "early": (1, 0)},
        outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
        n_folds=5,
        learner_folds=2,
        random_state=0,
        simultaneous=False,
    ).fit(frame, outcome="Y", **SHARED)
    yield "superlearner", lambda: LTMLE(
        {"always": 1, "never": 0},
        outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(),
        treatment_learner=sl,
        censoring_learner=sl,
        n_folds=4,
        learner_folds=2,
        random_state=1,
        simultaneous=False,
    ).fit(frame, outcome="Y", **SHARED)
    sframe, _ = make_longitudinal_survival(n=800, seed=12)
    yield "survival", lambda: LTMLE(
        {"always": 1, "never": 0},
        outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
        n_folds=3,
        learner_folds=2,
        random_state=2,
        simultaneous=False,
    ).fit(sframe, outcome=("Y1", "Y2"), **SHARED)


def main(mode):
    OUT.mkdir(exist_ok=True)
    bad = 0
    for name, run in subjects():
        a = arrays(run())
        path = OUT / f"{name}.npz"
        if mode == "record":
            np.savez(path, **a)
            print(name, "recorded", len(a))
            continue
        saved = np.load(path)
        if set(saved.files) != set(a):
            print(name, "KEYS", sorted(set(saved.files) ^ set(a))[:5])
            bad += 1
            continue
        diff = [k for k in saved.files if not np.array_equal(saved[k], a[k], equal_nan=True)]
        print(name, "EQUAL" if not diff else f"DIFF {diff[:5]}")
        bad += bool(diff)
    print("FAILURES", bad)


main(sys.argv[2])
