import os, sys
for v in ("OMP", "OPENBLAS", "MKL"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.special import expit, softmax
from cleverly.learners import _l1_logistic as L
mod = __import__(os.environ.get("MOD", "pn3"))

def make(kind, seed):
    rng = np.random.default_rng(seed)
    n, p, K = 2000, 8, 2
    w = None
    if kind == "pgtn": n, p = 60, 120
    if kind == "three": K = 3
    x = rng.normal(size=(n, p))
    if kind == "collinear": x[:, 1] = x[:, 0] * 0.999 + np.sqrt(1 - 0.999**2) * rng.normal(size=n)
    if kind == "constant": x[:, 2] = 1.5
    lin = 0.6 * x[:, 0] - 0.4 * x[:, 1] + 0.3 * x[:, 2]
    if kind == "quasi": lin = 6 * x[:, 0]
    if kind == "rare": lin = lin - 4.0
    if K == 2:
        y = rng.binomial(1, expit(lin))
    else:
        eta = np.column_stack([np.zeros(n), lin, -lin + 0.5 * x[:, 3]])
        pr = softmax(eta, axis=1); u = rng.random(n)
        y = (u[:, None] > np.cumsum(pr, axis=1)).sum(axis=1)
    if kind == "weighted": w = rng.lognormal(size=n)
    if kind == "zeros": w = np.where(rng.random(n) < 0.2, 0.0, 1.0)
    return x, y, w

kinds = ["plain", "weighted", "three", "collinear", "quasi", "rare", "constant", "zeros", "pgtn"]
for kind in kinds:
    worst = dict(dprob=0, dcoef=0, flips=0, kkt=0, status=0)
    for seed in range(int(os.environ.get("SEEDS", 10))):
        x, y, w = make(kind, seed)
        grid = L.default_penalty_grid(x, y, w)
        try:
            base = L.penalty_path(x, y, w, grid); bs = "ok"
        except L.L1ConvergenceError:
            base = L.penalty_path(x, y, w, grid[:-1]); bs = "refuse"
        prob, new = mod.path(x, y, w, grid[:-1] if bs == "refuse" else grid)
        ns = "ok"
        for b, f in zip(base, new):
            if f[1] is None: continue
            if not f[3] <= L.KKT_TOLERANCE: ns = "fail"
            eta = f[1] + prob.z @ f[2]
            if eta.shape[1] == 2:
                q = expit(eta[:, 1] - eta[:, 0]); pn_ = np.column_stack([1 - q, q])
            else:
                pn_ = L._probabilities(eta)
            pb = b.predict_proba(x)
            worst["dprob"] = max(worst["dprob"], float(np.max(np.abs(pb - pn_))))
            cb, cn = b.coef[prob.used], f[2]
            if cb.shape[1] == 2: cb, cn = cb[:, 1], cn[:, 1]
            worst["flips"] += int(np.sum((cb != 0) != (cn != 0)))
            worst["dcoef"] = max(worst["dcoef"], float(np.max(np.abs(cb - cn))))
            worst["kkt"] = max(worst["kkt"], f[3])
        if ns != "ok": worst["status"] += 1
    print(kind, {k: (f"{v:.1e}" if isinstance(v, float) else v) for k, v in worst.items()}, flush=True)
