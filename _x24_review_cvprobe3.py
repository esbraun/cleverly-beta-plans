"""X24 review probe: cv_evaluation SE calibration with a cluster-level covariate, few clusters."""
import sys, warnings
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators.tmle import TMLE
warnings.simplefilter("ignore")

def draw(J, m, rng):
    W1 = np.repeat(rng.normal(size=J), m)
    W2 = rng.normal(size=J * m)
    A = rng.binomial(1, expit(0.3 * W1 + 0.3 * W2))
    Y = rng.binomial(1, expit(-0.2 + 0.5 * A + 2.0 * W1 + 0.3 * W2))
    return pd.DataFrame({"Y": Y, "A": A, "W1": W1, "W2": W2, "cluster": np.repeat(np.arange(J), m)})

J, V, reps = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
out = {"stacked": ([], []), "foldtarget": ([], [])}
for seed in range(reps):
    frame = draw(J, 30, np.random.default_rng(seed))
    for label, cv in (("stacked", {}), ("foldtarget", {"targeting_scheme": "fold"})):
        est = TMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
                   treatment_learner=LogisticRegression(C=1e6, max_iter=1000),
                   n_folds=V, random_state=seed, **cv,
                   estimands=("ey0", "ey1", "ate")).fit(
            frame, outcome="Y", treatment="A", covariates=["W1", "W2"], id="cluster").single()["ey1"]
        out[label][0].append(est.psi); out[label][1].append(est.plugin_std_error)
for label, (psi, se) in out.items():
    print(J, V, label, "sd", round(float(np.std(psi, ddof=1)), 4), "mean se", round(float(np.mean(se)), 4),
          "ratio", round(float(np.mean(se) / np.std(psi, ddof=1)), 3))
