import sys, time, tracemalloc, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly.estimators._nuisance as nu
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
n, p, bins = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = W[:, 0] + rng.normal(size=n)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.3 * A + W[:, 1])))).astype(float)
frame = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); frame["A"] = A; frame["Y"] = Y
D = W.nbytes
orig = nu.fit_conditional_density
rec = {}
def wrapped(*a, **k):
    before = tracemalloc.get_traced_memory()[0]
    tracemalloc.reset_peak()
    out = orig(*a, **k)
    cur, pk = tracemalloc.get_traced_memory()
    rec["density_peak"] = (pk - base) / D; rec["after_density"] = (cur - base) / D; rec["before"]=(before-base)/D
    tracemalloc.reset_peak()
    return out
nu.fit_conditional_density = wrapped
kw = {} if bins == 0 else {"density_bins": bins}
eng = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
           policies=[Shift(1.0, cap=float(np.median(A))), Shift(0.0, cap=None)], n_folds=3, random_state=0, simultaneous=False, **kw)
tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
r = eng.fit(frame, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)], treatment_kind="continuous")
cur, pk = tracemalloc.get_traced_memory()
print(f"n={n} p={p} bins={bins}: before density {rec['before']:.2f}, density-phase peak {rec['density_peak']:.2f}, live after density {rec['after_density']:.2f}, later peak {(pk-base)/D:.2f}, end {(cur-base)/D:.2f} designs")
