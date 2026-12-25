"""Floors and solvers compared in this check, for arm means of one point fit.

now, plan, tiny: the library's iterative solver with its pair replaced (clip at the start and after every step).
start: clip the start at the plan's pair, then carry logits with no projection.
interior: keep every prediction strictly inside (0, 1), put exact 0 and 1 at the plan's pair, carry logits.
resid: the plan's rule with RMS(y - Q)/sqrt(n) as a second limit per group; clip at the start and after every step.
residstart: the same pair at the start only.
raw: put exact 0 and 1 at 1e-12, carry logits.
"""
import warnings
import numpy as np
from scipy.special import expit, logit
import cleverly.fluctuation.iterative as it
from cleverly.fluctuation.iterative import InitialFit, solve_fluctuation
from cleverly.fluctuation.submodel import Submodel
warnings.filterwarnings("ignore")
PAIR = [5e-4, 1 - 5e-4]
it.shrink_probabilities = lambda p, alpha: np.clip(np.asarray(p, float), *PAIR)

def r(y, cap=5e-4):
    s = y.sum()
    if s <= 0: return np.inf
    E = s**2 / (y * y).sum()
    return y.mean() / (np.sqrt(E) * max(1, np.log(E)))
def plan_pair(y, groups, cap=5e-4):
    return min([cap] + [r(y[g]) for g in groups]), 1 - min([cap] + [r(1 - y[g]) for g in groups])

def resid_pair(y, q, groups, cap=5e-4):
    """m/sqrt(E) equals RMS(y)/sqrt(n). Take the smaller of it and RMS(y - Q)/sqrt(n), Q the unclipped initial fit."""
    lo = hi = cap
    for g in groups:
        k = g.sum(); s = np.sqrt(np.mean((y[g] - q[g])**2) / k)
        for side, v in ((0, y[g]), (1, 1 - y[g])):
            if v.sum() <= 0: continue
            E = v.sum()**2 / (v * v).sum(); c = max(min(np.sqrt(np.mean(v * v) / k), s) / max(1, np.log(E)), 1e-12)
            if side: hi = min(hi, c)
            else: lo = min(lo, c)
    return lo, 1 - hi

def free_arm(y, x, h, allx, allh, tol=1e-10):
    """Logistic fluctuation of one arm on carried logits, Newton with halving."""
    if y.sum() <= 0 or (1 - y).sum() <= 0: return 0., False
    e = 0.; f = lambda e: (y * np.logaddexp(0, -(x + h * e)) + (1 - y) * np.logaddexp(0, x + h * e)).sum()
    cur = f(0.); scale = (h * y).sum() + (h * (1 - y)).sum()
    for _ in range(200):
        p = expit(x + h * e); g = (h * (y - p)).sum()
        if abs(g) <= tol * scale: return e, True
        H = (h * h * p * (1 - p)).sum(); s = np.clip(g / max(H, 1e-300), -5 / h.mean(), 5 / h.mean()); L = 1.
        while L > 1e-10:
            c = f(e + L * s)
            if c <= cur + 1e-12 * abs(cur): break
            L /= 2
        else: return e, False
        e += L * s; cur = c
    return e, False

def fit(Y, A, Q, G, rule):
    """Q (n, 2), G = P(A=1). Returns ey0, ey1, ate as (psi, se), converged."""
    A = A.astype(int); n = len(Y); H = np.c_[(1 - A) / (1 - G), A / G]
    lo, hi = {"now": (5e-4, 1 - 5e-4), "tiny": (1e-9, 1 - 1e-9), "raw": (1e-12, 1 - 1e-12)}.get(rule) or (resid_pair(Y, Q[np.arange(n), A], [A == 0, A == 1]) if rule.startswith("resid") else plan_pair(Y, [A == 0, A == 1]))
    if rule in ("now", "tiny", "plan", "resid"):
        PAIR[:] = lo, hi
        arms = {0.: np.c_[1 / (1 - G), 0 * G], 1.: np.c_[0 * G, 1 / G]}
        F = solve_fluctuation(Y, InitialFit(Q[np.arange(n), A], {0.: Q[:, 0], 1.: Q[:, 1]}), Submodel(observed=H, arms=arms, names=("a", "b"), group="mean"), np.ones(n), alpha=.9995, warn=False)
        q = np.c_[F.targeted.arms[0.], F.targeted.arms[1.]]; ok = F.converged
    else:
        P = np.clip(Q, lo, hi) if rule in ("start", "raw", "residstart") else np.where(Q <= 0, lo, np.where(Q >= 1, hi, Q))
        X = np.log(P) - np.log1p(-P); q = np.empty_like(Q); ok = True
        for a in (0, 1):
            m = A == a; h = 1 / (G if a else 1 - G); e, c = free_arm(Y[m], X[m, a], h[m], X[:, a], h); ok &= c
            q[:, a] = expit(X[:, a] + h * e)
    ic = np.c_[H[:, 0] * (Y - q[:, 0]) + q[:, 0], H[:, 1] * (Y - q[:, 1]) + q[:, 1]]; d = ic[:, 1] - ic[:, 0]
    s = np.sqrt(n)
    return [q[:, 0].mean(), ic[:, 0].std() / s, q[:, 1].mean(), ic[:, 1].std() / s, (q[:, 1] - q[:, 0]).mean(), d.std() / s, float(ok)]
import os
RULES = tuple(os.environ.get("RULES", "now,plan,tiny,start,interior,raw").split(","))
def table(Z, T, rules=RULES, base=0):
    Z = np.asarray(Z)
    for i, k in enumerate(rules):
        z = Z[:, i]; o = []
        for j, nm in enumerate(("ey0", "ey1", "ate")):
            e = z[:, 2 * j] - T[j]; sd = e.std()
            o.append(f"{nm} b/se {e.mean()/z[:,2*j+1].mean():7.2f} sd/now {min(sd/max(Z[:,base,2*j].std(),1e-300),1e4):6.3f} se/sd {min(z[:,2*j+1].mean()/max(sd,1e-300),1e4):5.2f} cov {np.mean(abs(e)<=1.96*z[:,2*j+1]):.3f}")
        print(f"  {k:9s}" + " | ".join(o) + f" | conv {z[:,6].mean():.2f}", flush=True)
