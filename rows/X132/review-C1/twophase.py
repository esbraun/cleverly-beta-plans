"""Probe: plan-C 2.6 two-phase V, and the test 4.5 'Monte Carlo over Poisson phase-two draws
on a fixed cohort'. One group (calibration in the large), oracle s, known pi.

Law: W ~ N(0,1); s = expit(-1.5 + W); A ~ Bern(s); Y ~ Bern(expit(-2 + 1.5 A + W));
phase two: pi = 0.9 if Y = 1 else 0.15 (outcome dependent, V = Y).
Moment m = sum_cohort (S/pi) (A/s - 1) (arm 1 member, one group).
"""
import numpy as np
from scipy.special import expit

rng = np.random.default_rng(7)
n = 4000

def cohort():
    W = rng.normal(size=n); s = expit(-1.5 + W); A = (rng.random(n) < s).astype(float)
    Y = (rng.random(n) < expit(-2 + 1.5 * A + W)).astype(float)
    pi = np.where(Y == 1, 0.9, 0.15)
    return s, A, pi

def V_plan(s, A, pi, S):
    x = A / s - 1
    return np.sum(S * ((1 - s) / (s * pi) + x**2 * (1 - pi) / pi**2))

def V_sampling_only(s, A, pi, S):
    x = A / s - 1
    return np.sum(S * x**2 * (1 - pi) / pi**2)

# full Monte Carlo over cohort and phase two
ms, vp, vs, mu_unw = [], [], [], []
for _ in range(4000):
    s, A, pi = cohort(); S = (rng.random(n) < pi).astype(float)
    x = A / s - 1
    ms.append(np.sum(S / pi * x)); vp.append(V_plan(s, A, pi, S)); vs.append(V_sampling_only(s, A, pi, S))
    mu_unw.append(np.sum(S * x))
ms = np.array(ms)
print(f"full MC: mean m {ms.mean():.1f}, var m {ms.var():.0f}; mean V_plan {np.mean(vp):.0f}; mean V without population term {np.mean(vs):.0f}")
print(f"unweighted moment mean {np.mean(mu_unw):.1f} (sd {np.std(mu_unw):.1f})")
# fixed cohort Monte Carlo
s, A, pi = cohort(); x = A / s - 1
mf = []
for _ in range(4000):
    S = (rng.random(n) < pi).astype(float); mf.append(np.sum(S / pi * x))
S = (rng.random(n) < pi).astype(float)
print(f"fixed cohort MC: var m {np.var(mf):.0f}; V_plan on one draw {V_plan(s, A, pi, S):.0f}; V without population term {V_sampling_only(s, A, pi, S):.0f}")
# expectations over phase two on the fixed cohort, exactly
print(f"fixed cohort exact: conditional var {np.sum(x**2 * (1 - pi) / pi):.0f}; "
      f"E[V_plan | cohort] {np.sum((1 - s) / s + x**2 * (1 - pi) / pi):.0f}; "
      f"E[V without population term | cohort] {np.sum(x**2 * (1 - pi) / pi):.0f}")
