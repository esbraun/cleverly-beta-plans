"""Replay S0 p1 replicate 148 (seed 21) under POP_TILT=engine and print, for the g tilt of each
pass (the first solve of a pass), the range of its offset logit g and of g, the number of rows with
g within 1e-12 of 0 or 1, the solved score and the failure code.  The plan's pilot passes lg(G) to
_newton_logistic unclipped; the shipped solve_mechanism clips g at _LOGIT_GUARD first.  A second
run repeats the replay with the g-tilt offset clipped as solve_mechanism clips it.
Usage (from this folder): POP_TILT=engine r5_nan148.py [passes]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
import numpy as np, pop, ownsd
from cleverly.fluctuation.mechanism import _LOGIT_GUARD
P = int(sys.argv[1]) if len(sys.argv) > 1 else 40
F = ownsd.LawF("S0"); Lg = pop.law_S("S0"); co = ownsd.glm_coefs(Lg)
rng = np.random.default_rng(21)
for r in range(149):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
orig = pop.tilt
for clip in (False, True):
    calls = []
    def tilt(off, C, y, w, iters=200, tol=1e-14):
        first = len(calls) % 3 == 0
        if clip and first:
            g = np.clip(pop.ex(off), _LOGIT_GUARD, 1 - _LOGIT_GUARD); off = np.log(g / (1 - g))
        beta = orig(off, C, y, w, iters=iters, tol=tol)
        if first:
            g = pop.ex(off)
            calls.append((np.nanmin(off), np.nanmax(off), int(np.sum((g < 1e-12) | (g > 1 - 1e-12))),
                          pop.TILT_SCORES[-1], pop.TILT_FAIL[-1]))
        else:
            calls.append(None)
        return beta
    pop.tilt = tilt
    with np.errstate(all="ignore"):
        e, it = ownsd.ipsi_est(dd, nu, "p1", False, max_pass=P)
    pop.tilt = orig
    print(f"g-tilt offset clipped at {_LOGIT_GUARD:g}: {clip}; passes run {it + 1}; estimates finite "
          f"{all(np.isfinite(v) for v in e.values())}")
    gl = [c for c in calls if c is not None]
    for i, (lo, hi, edge, sc, f) in enumerate(gl):
        if i < 3 or i >= 14 and i <= 22 or i == len(gl) - 1:
            print(f"  pass {i}: logit g in [{lo:.3g}, {hi:.3g}], rows at 0/1 {edge}, g score {sc:.2e}, failure {f}")
    pop.TILT_FAIL.clear(); pop.TILT_SCORES.clear(); pop.TILT_NEWTON.clear()
