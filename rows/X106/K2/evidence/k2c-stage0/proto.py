"""K2c stage 0 prototype: candidate in-house changes, bitwise check and timing (not code to ship).

Variants patch `_l1_logistic` in process. 'base' is main. Each variant must give every
intercept and coefficient of the default-grid path bitwise equal to base.
"""
import os
for v in ("OMP", "OPENBLAS", "MKL"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
import sys, time
import numpy as np
from scipy.special import expit
from cleverly.learners import _l1_logistic as L

ORIG_INIT, ORIG_HESS, ORIG_CD = L._Problem.__init__, L._hessian_parts, L._cd_class


def data(n, p, k=2, seed=20261114):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, max(p, 4)))[:, :p]
    if k == 2:
        t = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
    else:
        t = rng.integers(0, k, size=n)
    wt = rng.lognormal(0, 0.5, n)
    return w, t, wt


def init_cached(self, *a, **kw):
    ORIG_INIT(self, *a, **kw)
    self.z1 = np.column_stack([np.ones(self.n), self.z])


def hess_take(problem, intercept, coef, active):
    if not problem.binary:
        return ORIG_HESS(problem, intercept, coef, active)
    z, w, n = problem.z, problem.w, problem.n
    eta = intercept + z @ coef
    p = expit(eta[:, 1] - eta[:, 0])
    design = problem.z1.take([0] + [j + 1 for j, _ in active], axis=1)  # C order, as column_stack
    gradient = design.T @ (w * (p - problem.y[:, 1])) / n
    hessian = (design * (w * p * (1.0 - p))[:, None]).T @ design / n
    return gradient, hessian


def init_sq(self, *a, **kw):
    init_cached(self, *a, **kw)
    self.z2 = self.z**2


def cd_sq(problem, eta, intercept, coef, k, penalty):
    # same as main but column_scale from the cached z**2
    z, w, n = problem.z, problem.w, problem.n
    if problem.binary:
        margin = eta[:, 1] - eta[:, 0]
        p = expit(margin)
        target = problem.y[:, 1]
    else:
        probabilities = L._probabilities(eta)
        p = probabilities[:, k]
        target = problem.y[:, k]
    curvature = np.clip(p * (1.0 - p), L._CURVATURE_FLOOR, None)
    v = w * curvature / n
    residual = (target - p) / curvature
    column_scale = (v[:, None] * problem.z2).sum(axis=0)
    zt = problem.zf
    for _ in range(L._MAX_SWEEPS):
        largest = 0.0
        shift = float(v @ residual) / float(np.sum(v))
        intercept[k] += shift
        residual -= shift
        largest = max(largest, abs(shift) * np.sqrt(float(np.sum(v))))
        for j in range(problem.p):
            if column_scale[j] <= 0.0:
                continue
            old = coef[j, k]
            col = zt[j]
            update = float(col @ (v * residual)) + column_scale[j] * old
            new = L._soft(update, penalty) / column_scale[j]
            if new != old:
                residual -= col * (new - old)
                coef[j, k] = new
                largest = max(largest, abs(new - old) * np.sqrt(column_scale[j]))
        if largest < 1e-9:
            break


def setvariant(name):
    L._Problem.__init__, L._hessian_parts, L._cd_class = ORIG_INIT, ORIG_HESS, ORIG_CD
    if name in ("take", "take_sq", "take_sq_f"):
        L._Problem.__init__ = init_cached
        L._hessian_parts = hess_take
    if name in ("take_sq", "take_sq_f"):
        def init(self, *a, **kw):
            init_sq(self, *a, **kw)
            # 'take_sq' keeps strided columns (a view per column, as main); 'take_sq_f' a
            # contiguous transposed copy
            self.zf = np.ascontiguousarray(self.z.T) if name == "take_sq_f" else self.z.T
        L._Problem.__init__ = init
        L._cd_class = cd_sq


def run(x, t, wt, k):
    grid = L.default_penalty_grid(x, t, wt)
    t0 = time.perf_counter()
    fits = L.penalty_path(x, t, wt, grid, classes=list(range(k)))
    return time.perf_counter() - t0, fits


if __name__ == "__main__":
    out = {}
    for (n, p, k) in [(66_667, 4, 2), (66_667, 20, 2), (20_000, 6, 3)]:
        x, t, wt = data(n, p, k)
        ref = None
        for name in ("base", "take", "take_sq", "take_sq_f"):
            setvariant(name)
            times = []
            for _ in range(3):
                s, fits = run(x, t, wt, k)
                times.append(s)
            same = None
            if ref is None:
                ref = fits
            else:
                same = all(a.intercept.tobytes() == b.intercept.tobytes() and a.coef.tobytes() == b.coef.tobytes()
                           for a, b in zip(ref, fits))
            print(f"n={n} p={p} k={k} {name:10s} min {min(times):6.2f} s  bitwise={same}", flush=True)
