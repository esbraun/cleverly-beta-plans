"""Q-eq (plan-part2 section 5): estimates, SEs and every out-of-fold density, saved for an exact
comparison between baseline and candidate. Derived from part2-pilot/breakdown.py.

usage: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=<src> python q_eq.py OUT.npz
"""
import sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly.estimators._nuisance as nu
from cleverly.estimators import TMLE
from cleverly.interventions import Shift

n, p, bins = 20_000, 100, 10
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = W[:, 0] + rng.normal(size=n)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.3 * A + W[:, 1])))).astype(float)
frame = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); frame["A"] = A; frame["Y"] = Y
saved = []
real = nu.fit_conditional_density
def wrapped(*a, **k):
    out = real(*a, **k)
    saved.append(np.array(out[0].bin_probabilities, copy=True))
    return out
nu.fit_conditional_density = wrapped
eng = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
           policies=[Shift(1.0, cap=float(np.median(A))), Shift(0.0, cap=None)], density_bins=bins,
           n_folds=3, random_state=0, simultaneous=False)
r = eng.fit(frame, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)], treatment_kind="continuous")
est = r.to_frame()
num = est.select_dtypes("number")
np.savez(sys.argv[1], estimates=num.to_numpy(dtype=float), columns=np.array(num.columns, dtype=str),
         **{f"density_{i}": d for i, d in enumerate(saved)})
print(f"{len(saved)} density fits; columns {list(num.columns)}")
print(num.to_string())
