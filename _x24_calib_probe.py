"""X24: seeded calibration of the fixed fold-evaluated cluster variance (test design probe)."""

import importlib
import sys
import time
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.inference import cluster as cluster_module

tmle_module = importlib.import_module("cleverly.estimators.tmle")
warnings.simplefilter("ignore")
print(cleverly.__file__)

SEEN = []
ORIGINAL = tmle_module.cross_validated_variance


def recording(ic, folds, cluster=None):
    folds = [np.asarray(f) for f in folds]
    new = ORIGINAL(ic, folds, cluster)
    codes = np.asarray(cluster)
    old = sum(
        float(np.sum(cluster_module.cluster_sums(ic[i], codes[i]) ** 2)) / i.size**2 for i in folds
    ) / len(folds) ** 2
    SEEN.append((old, new))
    return new


tmle_module.cross_validated_variance = recording


def draw(J, m, rng):
    W1 = np.repeat(rng.normal(size=J), m)
    W2 = rng.normal(size=J * m)
    A = rng.binomial(1, expit(0.3 * W1 + 0.3 * W2))
    Y = rng.binomial(1, expit(-0.2 + 0.5 * A + 2.0 * W1 + 0.3 * W2))
    return pd.DataFrame({"Y": Y, "A": A, "W1": W1, "W2": W2, "cluster": np.repeat(np.arange(J), m)})


reps = int(sys.argv[1])
m = int(sys.argv[2]) if len(sys.argv) > 2 else 30
start = time.time()
psi = []
for seed in range(reps):
    frame = draw(40, m, np.random.default_rng(seed))
    est = (
        tmle_module.TMLE(
            outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
            treatment_learner=LogisticRegression(C=1e6, max_iter=1000),
            n_folds=10,
            random_state=seed,
            cv_evaluation=True,
            simultaneous=False,
            estimands=("ey1",),
        )
        .fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], id="cluster")
        .single()["ey1"]
    )
    psi.append(est.psi)
sd = float(np.std(psi, ddof=1))
old = np.sqrt([o for o, _ in SEEN])
new = np.sqrt([n for _, n in SEEN])
print("time", round(time.time() - start, 1), "fits", len(SEEN))
print("sd", sd, "old", float(np.mean(old)) / sd, "new", float(np.mean(new)) / sd, "ratio", float(np.mean(new) / np.mean(old)))
