"""Where the binned density's fit memory goes: per fold, the long table, then the learner fit."""
import sys, time, tracemalloc, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly.learners.density as dm
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
n, p, bins = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = W[:, 0] + rng.normal(size=n)
Y = (rng.random(n) < 1/(1+np.exp(-(0.3*A+W[:,1])))).astype(float)
frame = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); frame["A"] = A; frame["Y"] = Y
X = W.nbytes
log = []
real_exp, real_fit = dm._long_expansion, dm.fit_learner
def exp(*a, **k):
    c0 = tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak(); t = time.time()
    out = real_exp(*a, **k)
    c1, pk = tracemalloc.get_traced_memory()
    log.append(("expansion", out[0].shape, round((c1-c0)/X, 2), round((pk-c0)/X, 2), round(time.time()-t, 2)))
    return out
def fit(*a, **k):
    c0 = tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak(); t = time.time()
    out = real_fit(*a, **k)
    c1, pk = tracemalloc.get_traced_memory()
    log.append(("learner fit", None, round((c1-c0)/X, 2), round((pk-c0)/X, 2), round(time.time()-t, 2)))
    return out
dm._long_expansion, dm.fit_learner = exp, fit
eng = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
           policies=[Shift(1.0, cap=float(np.median(A))), Shift(0.0, cap=None)], density_bins=bins, n_folds=3, random_state=0, simultaneous=False)
tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]; t = time.time()
r = eng.fit(frame, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)], treatment_kind="continuous")
cur, peak = tracemalloc.get_traced_memory()
for row in log: print(row)
print(f"n={n} p={p} bins={bins}: peak above start {(peak-base)/X:.2f} designs; {time.time()-t:.0f}s")
