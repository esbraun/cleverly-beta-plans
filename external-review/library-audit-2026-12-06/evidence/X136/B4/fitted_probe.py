import sys, time, tracemalloc, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import FittedPolicy, Shift
n, p = int(sys.argv[2]), int(sys.argv[3]); mode = sys.argv[1]
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = W[:, 0] + rng.normal(size=n); Y = (rng.random(n) < 1/(1+np.exp(-(0.3*A+W[:,1])))).astype(float)
frame = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); frame["A"] = A; frame["Y"] = Y
design = W.nbytes
def fit(fr): return Shift(1.0, cap=float(np.median(fr["A"])))
pol = FittedPolicy("fitted", fit=fit, target="fold_average") if mode == "fitted" else Shift(1.0, cap=float(np.median(A)))
eng = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
           policies=[pol, Shift(0.0, cap=None)], density_bins=10, n_folds=3, random_state=0, simultaneous=False)
tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]; t = time.time()
r = eng.fit(frame, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)], treatment_kind="continuous")
cur, peak = tracemalloc.get_traced_memory()
print(mode, f"peak above start {(peak-base)/design:.2f} designs; kept {(cur-base)/design:.2f}; {time.time()-t:.0f}s")
