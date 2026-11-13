"""Prototype: exact-slope step for the point fit; compare iterations with the old search.

Usage (from the cleverly-tmle root, PYTHONPATH=.): proto_step_point.py <old|new>
"""
import sys, warnings
import numpy as np
from scipy.optimize import brentq
from cleverly.fluctuation import iterative as it
from cleverly.utils.bounds import expit
from tests.unit import test_step_bound as tsb
from tests.unit.test_step_bound import TestRelativeReachability as R
from cleverly.datasets import make_linear_ate, make_binary_outcome

EPS = np.finfo(float).eps
orig = it._bounded_step
calls = []

def exact_step(x, y, offset, weights, score, delta, search):
    direction = score / np.linalg.norm(score)
    if not search:
        return delta * direction, delta
    total = float(weights.sum())
    c = x @ direction
    if total <= 0.0 or not np.any(c):
        return np.zeros_like(direction), 0.0
    def g(t):
        return -float(np.sum(weights * (y - expit(offset + t * c)) * c)) / total
    g0 = g(0.0)
    if not g0 < 0.0:
        return np.zeros_like(direction), 0.0
    gd = g(delta)
    if gd <= 0.0:
        t = delta; n = 2
    else:
        t, r = brentq(g, 0.0, delta, xtol=1e-300, rtol=4 * EPS, maxiter=200, full_output=True, disp=False)
        n = r.function_calls + 2
    calls.append(n)
    return t * direction, t

mode = sys.argv[1]
if mode == "new":
    it._bounded_step = exact_step
s = tsb.setting()
print("deviation vs reference (old reference)", tsb.deviation(s, tsb.DELTA, True, steps=6))
for name, frame in (("cont", make_linear_ate(n=400, seed=2)[0]), ("bin", make_binary_outcome(n=400, seed=17)[0])):
    for delta in (0.01, 0.05, 0.25):
        calls.clear()
        d = R.fit(frame, step_bound=delta)
        l = R.fit(frame, step_bound=delta, max_iter=1000)
        print(name, delta, "default:", d.converged, d.n_iter, f"{d.relative_score_norm:.2e}", d.failure,
              "| long:", l.converged, l.n_iter, f"{l.relative_score_norm:.2e}", "evals/step", (np.mean(calls) if calls else None))
