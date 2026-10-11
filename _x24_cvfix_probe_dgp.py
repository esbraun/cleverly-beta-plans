"""X24 remediation probe: old vs J_v/(J_v-1) cluster rule for cv_evaluation=True (no worktree edit)."""

import sys
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

import cleverly
import importlib
tmle_module = importlib.import_module("cleverly.estimators.tmle")
from cleverly.inference import cluster as cluster_module

warnings.simplefilter("ignore")
print(cleverly.__file__)
ORIGINAL = cluster_module.cross_validated_variance
SEEN: list[tuple[float, float]] = []
import os
RULE = os.environ.get('RULE', 'factor')


def corrected(ic, folds, cluster=None):
    folds = [np.asarray(f) for f in folds]
    old = ORIGINAL(ic, folds, cluster)
    if cluster is None:
        return old
    ic = np.asarray(ic, dtype=float)
    codes = np.asarray(cluster)
    total = 0.0
    for index in folds:
        sums = cluster_module.cluster_sums(ic[index], codes[index])
        j = sums.shape[0]
        if RULE == "centered":
            total += j * float(np.var(sums, ddof=1)) / index.size**2
        else:
            total += j / (j - 1) * float(np.sum(sums**2)) / index.size**2
    new = total / len(folds) ** 2
    SEEN.append((old, new))
    return new


tmle_module.cross_validated_variance = corrected


def draw_old(J, m, rng):
    W1 = np.repeat(rng.normal(size=J), m)
    W2 = rng.normal(size=J * m)
    A = rng.binomial(1, expit(0.3 * W1 + 0.3 * W2))
    Y = rng.binomial(1, expit(-0.2 + 0.5 * A + 2.0 * W1 + 0.3 * W2))
    return pd.DataFrame(
        {"Y": Y, "A": A, "W1": W1, "W2": W2, "cluster": np.repeat(np.arange(J), m)}
    )


from cleverly.datasets import make_clustered


def draw(J, m, rng):
    frame, _ = make_clustered(n=J * 10, cluster_size=10, seed=int(rng.integers(2**31)), family="binomial")
    return frame


J, V, reps = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
psi, old_se, new_se = [], [], []
for seed in range(reps):
    frame = draw(J, 30, np.random.default_rng(seed))
    SEEN.clear()
    est = (
        tmle_module.TMLE(
            outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
            treatment_learner=LogisticRegression(C=1e6, max_iter=1000),
            n_folds=V,
            random_state=seed,
            cv_evaluation=True,
            estimands=("ey0", "ey1", "ate"),
        )
        .fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], id="cluster")
        .single()["ey1"]
    )
    psi.append(est.psi)
    new_se.append(est.plugin_std_error)
    # the ey1 call is the second (ey0, ey1, ate order may vary); match on the new variance
    match = [o for o, n in SEEN if abs(np.sqrt(n) - est.plugin_std_error) < 1e-12]
    old_se.append(float(np.sqrt(match[0])))
sd = float(np.std(psi, ddof=1))
print(J, V, "sd", round(sd, 4), "old ratio", round(np.mean(old_se) / sd, 3),
      "new ratio", round(np.mean(new_se) / sd, 3))
