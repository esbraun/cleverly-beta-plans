"""Exact independent reference (bisection on the analytic slope) vs the prototype exact step."""
import sys, numpy as np
sys.argv = ["x", "new"]
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "proto_step_point.py")).read().split("mode = sys.argv[1]")[0])
it._bounded_step = exact_step
from tests.unit import test_step_bound as tsb

def bisect_length(slope, delta):
    if not slope(0.0) < 0.0: return 0.0
    if slope(delta) <= 0.0: return delta
    lo, hi = 0.0, delta
    while True:
        mid = 0.5 * (lo + hi)
        if mid <= lo or mid >= hi: return mid
        if slope(mid) < 0.0: lo = mid
        else: hi = mid

def ref(y, p0, x, w, delta, steps):
    p = np.clip(p0, 1 - tsb.ALPHA, tsb.ALPHA); eps_ = np.zeros(x.shape[1]); out = []
    for _ in range(steps):
        score = np.mean(w[:, None] * x * (y - p)[:, None], axis=0)
        nrm = np.sqrt(np.sum(score**2))
        if nrm == 0: break
        d = score / nrm; c = x @ d
        sl = lambda t: -np.sum(w * (y - expit(tsb.logit(p) + t * c)) * c) / np.sum(w)
        t = bisect_length(sl, delta)
        eps_ = eps_ + t * d
        p = np.clip(expit(tsb.logit(p) + t * c), 1 - tsb.ALPHA, tsb.ALPHA)
        out.append((t, eps_.copy(), p.copy()))
    return out

s = tsb.setting()
sub = tsb.mean_submodel(s["a"], s["g1"])
for delta in (tsb.DELTA, 0.3, 0.05):
    walk = ref(s["y"], s["initial"].observed, sub.observed, s["ones"], delta, 8)
    worst = 0
    for k, (t, e, p) in enumerate(walk, 1):
        fit = tsb.walk_solver(s, k, step_bound=delta, step_search=True)
        worst = max(worst, np.max(np.abs(fit.epsilon - e)), np.max(np.abs(fit.targeted.observed - p)))
    print(delta, "lengths", [f"{t:.3e}" for t, _, _ in walk], "worst", worst)
