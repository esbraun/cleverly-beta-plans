"""X146 probe 06: folds, SplitPlan and CrossFitting (T14 fold plans, C3, C4, C7).

- random_partition equals KFold(shuffle) and GroupKFold(shuffle) as its docstring states;
- make_folds covers every row once and keeps clusters whole;
- CrossFitting's four documented refusals raise MethodConfigurationError;
- SplitPlan round trip: reuse gives the same fold fingerprint; a label-only plan is refused;
  a bound plan on other rows is refused; unbound() reuses;
- an unseeded fit (random_state=None) and an unseeded public SuperLearner leave NumPy's global
  RNG untouched.

Run: python -I p06_folds_splitplan.py
"""

from __future__ import annotations

import traceback
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import GroupKFold, KFold

from cleverly import ATE, CausalStudy, CrossFitting, PointTreatment, SplitPlan, SuperLearner, TMLEMethod, ModelSpec, Runtime
from cleverly.learners import Folds, make_folds, random_partition


def attempt(label, func):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            print(f"[{label}] OK {func()}")
        except Exception as exc:  # noqa: BLE001
            print(f"[{label}] {type(exc).__name__}: {str(exc)[:220]}")
    for w in caught:
        print(f"    warn {w.category.__name__}: {str(w.message)[:160]}")


def law(n=600, seed=0):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 2))
    a = rng.binomial(1, 1 / (1 + np.exp(-0.5 * w[:, 0])))
    y = rng.binomial(1, 1 / (1 + np.exp(-(w[:, 0] + 0.5 * a))))
    return pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y, "team": rng.integers(0, 50, n)})


if __name__ == "__main__":
    # Docstring equivalences.
    for n, k, seed in [(103, 5, 0), (10, 3, 7), (1000, 10, 2**32 - 1)]:
        ours = random_partition(n, k, seed=seed).assignment
        ref = np.empty(n, dtype=int)
        for f, (_, test) in enumerate(KFold(k, shuffle=True, random_state=seed).split(np.zeros(n))):
            ref[test] = f
        print(f"[KFold equivalence n={n} k={k}] equal={np.array_equal(ours, ref)}")
    groups = np.random.default_rng(1).integers(0, 37, size=500)
    ours = random_partition(500, 5, cluster=groups, seed=4).assignment
    ref = np.empty(500, dtype=int)
    for f, (_, test) in enumerate(GroupKFold(5, shuffle=True, random_state=4).split(np.zeros(500), groups=groups)):
        ref[test] = f
    print(f"[GroupKFold equivalence] equal={np.array_equal(ours, ref)} same_partition={len(set(zip(ours, ref))) == 5}")
    f = make_folds(500, 7, cluster=groups, random_state=3)
    whole = all(np.unique(f.assignment[groups == g]).size == 1 for g in np.unique(groups))
    print(f"[make_folds clusters whole] {whole} sizes={np.bincount(f.assignment).tolist()}")

    # CrossFitting refusals.
    for kw in [dict(repeats=0), dict(repeats=2, enabled=False), dict(enabled=True, n_folds=1), dict(stratify_by="treatment"), dict(n_folds=0), dict(learner_folds=1), dict(learner_folds=0)]:
        attempt(f"CrossFitting({kw})", lambda kw=kw: CrossFitting(**kw))

    frame = law()
    effect = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(ATE(reference=0))
    models = ModelSpec(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression())
    base = effect.estimate(method=TMLEMethod(models=models, cross_fitting=CrossFitting(n_folds=5), runtime=Runtime(random_state=3)))
    plan = base.split_plan
    attempt(
        "reuse result.split_plan",
        lambda: (lambda r: f"same_fingerprint={r.provenance.fold_fingerprint == plan.fingerprint} psi_equal={r['ate'].psi == base['ate'].psi}")(
            effect.estimate(method=TMLEMethod(models=models, cross_fitting=CrossFitting(n_folds=5, split_plan=plan), runtime=Runtime(random_state=99)))
        ),
    )
    label_only = SplitPlan.from_folds([Folds(np.arange(600) % 5, 5)]) if hasattr(SplitPlan, "from_folds") else None
    attempt("label-only plan", lambda: effect.estimate(method=TMLEMethod(models=models, cross_fitting=CrossFitting(n_folds=5, split_plan=label_only))).to_frame()["psi"].iloc[0])
    other = CausalStudy(law(500, 1), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(ATE(reference=0))
    attempt("bound plan on other rows", lambda: other.estimate(method=TMLEMethod(models=models, cross_fitting=CrossFitting(n_folds=5, split_plan=plan))).to_frame()["psi"].iloc[0])
    same_n = CausalStudy(law(600, 2), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(ATE(reference=0))
    attempt("bound plan on other rows of same n", lambda: same_n.estimate(method=TMLEMethod(models=models, cross_fitting=CrossFitting(n_folds=5, split_plan=plan))).to_frame()["psi"].iloc[0])
    attempt("unbound plan on other rows of same n", lambda: same_n.estimate(method=TMLEMethod(models=models, cross_fitting=CrossFitting(n_folds=5, split_plan=plan.unbound()))).to_frame()["psi"].iloc[0])
    attempt("plan with wrong n_folds", lambda: effect.estimate(method=TMLEMethod(models=models, cross_fitting=CrossFitting(n_folds=4, split_plan=plan))).to_frame()["psi"].iloc[0])

    # Global RNG with no seed anywhere.
    np.random.seed(5)
    before = np.random.get_state()[1].copy()
    effect.estimate(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), n_folds=5)
    print(f"[unseeded fit leaves global RNG] {np.array_equal(before, np.random.get_state()[1])}")
    np.random.seed(5)
    before = np.random.get_state()[1].copy()
    x = frame[["W1", "W2"]].to_numpy()
    SuperLearner(library=[("a", LogisticRegression()), ("b", LogisticRegression(C=0.1))], n_folds=3).fit(x, frame["Y"].to_numpy())
    print(f"[unseeded classification SuperLearner leaves global RNG] {np.array_equal(before, np.random.get_state()[1])}")
    np.random.seed(5)
    before = np.random.get_state()[1].copy()
    SuperLearner(library=[("a", LinearRegression())], n_folds=3).fit(x, frame["W1"].to_numpy())
    print(f"[unseeded regression SuperLearner leaves global RNG] {np.array_equal(before, np.random.get_state()[1])}")
    np.random.seed(5)
    before = np.random.get_state()[1].copy()
    effect.estimate(n_folds=2, learner_folds=2)
    print(f"[unseeded default-library fit leaves global RNG] {np.array_equal(before, np.random.get_state()[1])}")
