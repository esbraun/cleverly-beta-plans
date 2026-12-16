"""X142 part 3 pilot: the hazard tables a binned-density point shift fit builds, against its peak.

usage: python table_sizes.py <n> <p> [bins] [ratio]  (cell as peak_binned.py)
Wraps cleverly.learners.density._long_expansion to record each table's bytes, records and
hazard count, and reads the traced peak (tracemalloc) in designs (n p 8 bytes).
"""
import sys, time, tracemalloc, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.learners import density as dens

n, p = int(sys.argv[1]), int(sys.argv[2])
bins = int(sys.argv[3]) if len(sys.argv) > 3 else 10
ratio = sys.argv[4] if len(sys.argv) > 4 else None
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = W[:, 0] + rng.normal(size=n)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.3 * A + W[:, 1])))).astype(float)
frame = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); frame["A"] = A; frame["Y"] = Y
D = W.nbytes
tables = []
orig = dens._long_expansion
def wrapped(w, b, n_hazards, *args, **kw):
    out = orig(w, b, n_hazards, *args, **kw)
    design = out[0]
    nbytes = getattr(design, "nbytes", None) or getattr(getattr(design, "data", None), "nbytes", 0)
    tables.append((w.shape[0], n_hazards, design.shape, nbytes, tracemalloc.get_traced_memory()[0] - base))
    return out
dens._long_expansion = wrapped
extra = {} if ratio is None else {"ratio": ratio}
eng = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
           policies=[Shift(1.0, cap=float(np.median(A))), Shift(0.0, cap=None)], **({} if ratio == "classifier" or bins == 0 else {"density_bins": bins}),
           n_folds=3, random_state=0, simultaneous=False, **extra)
tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]; t = time.time()
eng.fit(frame, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)], treatment_kind="continuous")
peak = tracemalloc.get_traced_memory()[1]
print(f"n={n} p={p} bins={bins} ratio={ratio}: peak {(peak - base) / D:.2f} designs, {time.time() - t:.0f} s")
for rows, hz, shape, nb, live in tables:
    print(f"  table: {rows} rows, {hz} hazards, shape {shape}, {nb / D:.2f} designs; traced at return {live / D:.2f}")
