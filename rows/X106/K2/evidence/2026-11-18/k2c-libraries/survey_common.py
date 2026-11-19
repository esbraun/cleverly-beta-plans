"""Shared harness for the K2c survey benchmarks (same data and metrics as bench_glmnet.py).

Usage from a bench script: ``from survey_common import *`` then ``setup(n, p)`` and ``report``.
Side-installed libraries are appended to the END of sys.path, so the repo venv wins.
"""
import os
for _v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "NUMBA", "VECLIB_MAXIMUM", "BLIS"):
    os.environ.setdefault(f"{_v}_NUM_THREADS", "1")
import sys, time, warnings
import numpy as np
from scipy.special import expit
from cleverly.learners import _l1_logistic as L


def add_path(pkg):
    sys.path.append(f"/tmp/claude-0/k2c-survey/{pkg}")


class Data:
    pass


def setup(n, p, seed=20261114):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 4))
    t = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
    if p > 4:
        w = np.column_stack([w, rng.normal(size=(n, p - 4))])
    d = Data()
    d.x, d.t, d.wt = w, t, np.ones(n)
    d.grid = L.default_penalty_grid(w, t, d.wt)
    d.prob = L._Problem(w, np.asarray(t, np.int64), d.wt, 2)
    d.z = d.prob.z
    d.lams = d.grid[:-1]  # positive penalties; lambda = 0 (unpenalized MLE) is a separate Newton fit
    d.null = d.prob.null_gradient()
    return d


def kkts(d, intercepts, coefs):
    """KKT residuals under _Problem.kkt; coefs is (n_lambda, p) on the standardized z scale."""
    out = []
    for k, lam in enumerate(d.lams):
        c = np.zeros((d.z.shape[1], 2))
        c[:, 1] = coefs[k]
        out.append(d.prob.kkt(np.array([0.0, float(intercepts[k])]), c, float(lam)))
    return np.array(out)


def polish(d, intercepts, coefs):
    """Apply our _solve only to penalties below the null gradient whose KKT > 1e-10."""
    t0 = time.perf_counter()
    worst, npol = 0.0, 0
    for k, lam in enumerate(d.lams):
        if lam >= d.null:
            continue
        c = np.zeros((d.z.shape[1], 2))
        c[:, 1] = coefs[k]
        i0 = np.array([0.0, float(intercepts[k])])
        if d.prob.kkt(i0, c, float(lam)) <= L.KKT_TOLERANCE:
            continue
        npol += 1
        _, _, r = L._solve(d.prob, i0, c, float(lam))
        worst = max(worst, r)
    return time.perf_counter() - t0, worst, npol


def ours(d):
    s = time.perf_counter()
    ref = L.penalty_path(d.x, d.t, d.wt, d.grid, classes=[0, 1])
    return time.perf_counter() - s, max(f.kkt for f in ref)


def report(name, d, tfit, intercepts, coefs, extra=""):
    r = kkts(d, intercepts, coefs)
    tp, worst, npol = polish(d, intercepts, coefs)
    n_above = int(np.sum(d.lams >= d.null))
    below = r[d.lams < d.null]
    print(f"RESULT {name} p={d.z.shape[1]} fit {tfit:.2f}s | max kkt {r.max():.2e} (below null {below.max():.2e}) median {np.median(r):.2e} "
          f"| polish {tp:.2f}s on {npol}/{len(r) - n_above} penalties, worst {worst:.1e} "
          f"| total {tfit + tp:.2f}s {extra}", flush=True)
    return r
