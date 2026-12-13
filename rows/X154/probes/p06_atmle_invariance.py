"""P06: adaptive TMLE row-order invariance with explicit folds (A17), outer-fold stratification
by S and S x Y (A16), and the stopping rule's converged pass (A15; the 50-pass warning is not
exercised here).

    OPENBLAS_NUM_THREADS=1 python p06_atmle_invariance.py
"""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import (AdaptiveTMLEMethod, CausalStudy, CrossFitting, ModelSpec, SplitPlan,
                      TrialATE, TrialWithExternalData)
from cleverly.learners.crossfit import random_partition

warnings.simplefilter("ignore")
rng = np.random.default_rng(0); n = 400
s = rng.binomial(1, 0.5, n); w1, w2 = rng.normal(size=n), rng.normal(size=n)
a = np.where(s == 1, rng.binomial(1, 0.5, n), rng.binomial(1, 0.3, n))
y = 1.0 + a + w1 + 0.5 * (1 - s) * (1 + a) + rng.normal(size=n)
frame = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "S": s})


def fit(f, folds=None, binary=False, **kw):
    cf = CrossFitting(n_folds=3, learner_folds=3,
                      split_plan=None if folds is None else SplitPlan.from_folds([folds]))
    m = AdaptiveTMLEMethod(models=ModelSpec(outcome_learner=LogisticRegression() if binary else LinearRegression(),
                                            treatment_learner=LogisticRegression()), cross_fitting=cf, **kw)
    d = TrialWithExternalData(outcome="Y", treatment="A", adjustment=("W1", "W2"), source="S")
    return CausalStudy(f, design=d).identify(TrialATE(population="trial")).estimate(method=m, random_state=1)


# A17 through the engine: SplitPlan verifies its labels against their recorded draw, so a
# permuted label vector is refused by the public API (a guard, not a finding).
from cleverly.estimators.atmle import fit_adaptive_tmle
import dataclasses
folds = random_partition(n, 3, seed=11)
perm = np.random.default_rng(5).permutation(n)

def engine(f, fo):
    return fit_adaptive_tmle(f["Y"].to_numpy(), f["A"].to_numpy(dtype=float), f["S"].to_numpy(dtype=float),
                             f[["W1", "W2"]].to_numpy(), outcome_learner=LinearRegression(),
                             treatment_learner=LogisticRegression(), source_learner=LogisticRegression(),
                             g_bounds=(0.01, 0.99), form="cv", population="trial", folds=fo,
                             inner_folds=3, random_state=7)

e0 = engine(frame, folds)
e1 = engine(frame.iloc[perm].reset_index(drop=True), dataclasses.replace(folds, assignment=np.asarray(folds.assignment)[perm]))
print("A17 explicit folds permuted with rows (engine): psi diff", e1.estimate - e0.estimate, "se diff", e1.std_error - e0.std_error)
r = fit(frame)
fa = r.folds.assignment
print("A16 S share by fold:", [round(frame.S[fa == k].mean(), 3) for k in range(3)])
fb = frame.assign(Y=(frame.Y > frame.Y.median()).astype(int))
rb = fit(fb, binary=True)
fa = rb.folds.assignment
print("A16 S x Y cell counts by fold:", [[int(((fa == k) & (fb.S == s_) & (fb.Y == y_)).sum()) for s_ in (0, 1) for y_ in (0, 1)] for k in range(3)])
print("A15 corrections:", rb.corrections_report())
