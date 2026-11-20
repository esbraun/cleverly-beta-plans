import os, sys
for v in ("OMP", "OPENBLAS", "MKL"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time, numpy as np
from scipy.special import expit, softmax
from cleverly.learners import _l1_logistic as L
import pn

from common import data
MOD = __import__(os.environ.get('MOD','pn'))
pn = MOD
n = int(sys.argv[1]); p = int(sys.argv[2]); K = int(sys.argv[3]); reps = int(sys.argv[4]) if len(sys.argv) > 4 else 1
x, t = data(n, p, K)
grid = L.default_penalty_grid(x, t, np.ones(n))
tb, tn = [], []
for r in range(reps):
    t0 = time.perf_counter(); base = L.penalty_path(x, t, None, grid); tb.append(time.perf_counter() - t0)
    for k in pn.STATS: pn.STATS[k] = 0
    t0 = time.perf_counter(); prob, new = pn.path(x, t, None, grid); tn.append(time.perf_counter() - t0)
# compare
maxkkt = max(f[3] for f in new)
dprob = 0.0; flips = 0; dcoef = 0.0
for b, f in zip(base, new):
    if f[1] is None: continue
    pb = b.predict_proba(x[:2000])
    eta = f[1] + prob.z[:2000] @ f[2]
    if K == 2:
        q = expit(eta[:, 1] - eta[:, 0]); pnew = np.column_stack([1 - q, q])
    else:
        pnew = L._probabilities(eta)
    dprob = max(dprob, float(np.max(np.abs(pb - pnew))))
    cb = b.coef[prob.used]; cn = f[2]
    if K == 2: cb, cn = cb[:, 1], cn[:, 1]
    flips += int(np.sum((cb != 0) != (cn != 0)))
    dcoef = max(dcoef, float(np.max(np.abs(cb - cn))))
print(f"n={n} p={p} K={K} base={np.median(tb):.3f}s new={np.median(tn):.3f}s ratio={np.median(tb)/np.median(tn):.2f} "
      f"maxkkt={maxkkt:.1e} dprob={dprob:.1e} dcoef={dcoef:.1e} flips={flips} stats={pn.STATS}")
