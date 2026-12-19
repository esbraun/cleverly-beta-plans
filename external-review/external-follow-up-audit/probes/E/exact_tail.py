"""E: exact probability mass of supported noncoverage. No random draws."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import itertools
import warnings
from math import comb, fsum
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment

SEED = 12192026
M = 1000

def fit(i, j, reverse=False):
    # Baseline charge + minor surcharge in i controls and j treated. No catastrophe.
    a = np.repeat([0, 1], M)
    b = np.r_[np.arange(M) < i, np.arange(M) < j]
    df = pd.DataFrame({"A": a, "Y": 100.0 - a + 10*b})
    if reverse:
        df = df.iloc[::-1].reset_index(drop=True)
    study = CausalStudy(df, design=PointTreatment(
        outcome="Y", treatment="A", randomized=True, adjustment=()))
    with warnings.catch_warnings(record=True) as logs:
        warnings.simplefilter("always")
        result = study.identify(ATE(reference=0)).estimate(
            outcome_learner=LinearRegression(n_jobs=1),
            treatment_learner=LogisticRegression(C=np.inf, max_iter=1000),
            cross_fit=False, random_state=SEED, n_jobs=1)
    if i == j == 10 and not reverse:
        print(result.summary())
        print(result["ate"].support)
    return result["ate"], [str(w.message) for w in logs]

def prob(k):
    return comb(M, k) * 0.01**k * 0.99**(M-k)

if __name__ == "__main__":
    # Control costs 100+10B, treated 99+10B+2000*H*Z. H~Ber(.001),
    # Z has survival z^-3 for z>=1, so E[Z]=1+integral_1^infinity z^-3 dz=1.5.
    truth = -1 + 2000 * .001 * 1.5
    print("true ATE", truth, "nominal miss budget 0.05")
    center, messages = fit(10, 10)
    print("center CI", center.ci, "warnings", messages, flush=True)
    other, _ = fit(10, 10, True)
    np.testing.assert_allclose(center.ci, other.ci, atol=1e-9)
    masses, clean, control, upper, observed = [], [], [], [], set()
    for i, j in itertools.product(range(7, 14), repeat=2):
        e, logs = fit(i, j) if (i,j) != (10,10) else (center, messages)
        lo, hi = e.ci
        mass = .999**M * prob(i) * prob(j)
        observed.add((e.support.label, e.support.row, e.inference))
        if e.support.label == "supported" and hi < 0 < truth:
            masses.append(mass)
            upper.append(hi)
            if not logs:
                clean.append(mass)
        if not lo <= -1 <= hi:  # remove catastrophe term from truth
            control.append(mass)
    print("labels", observed, "wrong sign", len(masses), "of 49")
    print("largest wrong-sign upper", max(upper, default=None))
    print("supported miss mass >=", fsum(masses), "warning-free >=", fsum(clean))
    print("coverage <=", 1-fsum(masses), "nominal .95")
    print("no-catastrophe truth misses on same cells", len(control), "expected 0")
