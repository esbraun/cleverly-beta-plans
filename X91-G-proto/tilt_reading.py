"""Prototype: the counterfactual-arm tilt reading (note 4.2) on the exact PointLaw.

Initial hazards read the arm only (wrong); propensity and censoring are the exact cell values.
One walk of the exponential-tilt universal submodel (Euclidean norm) solves every score.
Plug-in A: every unit reads the tilted hazard of arm a* (the note's reading, pytmle 0.6).
Plug-in B: only units with A = a* read it, the others keep the initial fit (concrete 1.0.5,
GStar = g.star.obs = 1{A = a*}).  With Euclidean norm both share the factual path.
"""
import numpy as np
from tests.discrete_law_point_survival import PointLaw, static

law = PointLaw("survival", 3, 2, False, False)
fr = law.long_frame([1.0, 2.0, 3.0])
W = fr["W"].to_numpy().astype(int); A = fr["A"].to_numpy().astype(int)
T = fr["time"].to_numpy(); D = fr["event"].to_numpy(); n = len(fr)
u = np.unique(T); M = len(u); ARMS = (0, 1); J = 2; K = (2.0, 3.0)
cnt = np.zeros((2, 3)); Y = np.zeros((2, 3, M)); d = np.zeros((2, 3, J, M)); c = np.zeros((2, 3, M))
for w in (0, 1):
    for a in range(3):
        s = (W == w) & (A == a); cnt[w, a] = s.sum()
        for m, um in enumerate(u):
            Y[w, a, m] = (s & (T >= um)).sum()
            for l in range(J):
                d[w, a, l, m] = (s & (T == um) & (D == l + 1)).sum()
            c[w, a, m] = (s & (T == um) & (D == 0)).sum()
pi = cnt / cnt.sum(axis=1, keepdims=True)
dG = c / np.maximum(Y - d.sum(axis=2), 1e-300)
Sc = np.cumprod(1 - dG, axis=-1); Scm = np.concatenate([np.ones((2, 3, 1)), Sc[..., :-1]], -1)
wgt = 1.0 / (pi[..., None] * Scm)                       # (w, a, m)
# wrong initial hazard: arm only, pooled over w
lam0 = np.zeros((2, 3, J, M))
for a in range(3):
    lam0[:, a] = d[:, a].sum(0) / Y[:, a].sum(0)[None, :]
lam0 = np.broadcast_to(lam0[0], (2, 3, J, M)).copy()
pw = np.array([(W == 0).mean(), (W == 1).mean()])

def curves(lam):
    S = np.cumprod(1 - lam.sum(2), -1); Sm = np.concatenate([np.ones((2, 3, 1)), S[..., :-1]], -1)
    F = np.cumsum(Sm[:, :, None] * lam, -1); return S, F

targets = [(a, j, np.searchsorted(u, t)) for a in ARMS for j in range(J) for t in K]

def scores(lam):
    S, F = curves(lam); out = []
    for a, j, k in targets:
        tot = 0.0
        for w in (0, 1):
            for m in range(k + 1):
                for l in range(J):
                    h = (l == j) - (F[w, a, j, k] - F[w, a, j, m]) / S[w, a, m]
                    tot += wgt[w, a, m] * h * (d[w, a, l, m] - Y[w, a, m] * lam[w, a, l, m])
        out.append(tot / n)
    return np.array(out), S, F

def direction(lam, v):
    S, F = curves(lam); out = np.zeros_like(lam)
    for p, (a, j, k) in enumerate(targets):
        for m in range(k + 1):
            for l in range(J):
                h = (l == j) - (F[:, a, j, k] - F[:, a, j, m]) / S[:, a, m]
                out[:, a, l, m] += v[p] * wgt[:, a, m] * h
    return out

lam = lam0.copy(); s, _, _ = scores(lam); dx = 0.05; steps = 0
while np.max(np.abs(s)) > 1e-13 and dx > 1e-14 and steps < 20000:
    nrm = np.linalg.norm(s); cand = lam * np.exp(dx * direction(lam, s / nrm))
    sc, _, _ = scores(cand)
    if np.linalg.norm(sc) > nrm:
        dx /= 2; continue
    lam, s = cand, sc; steps += 1
print(f"steps {steps}, max |P_n D*| = {np.max(np.abs(s)):.1e}")
_, F0 = curves(lam0); _, F1 = curves(lam)
for a, j, k in targets:
    truth = law.functional(law.probs, static(a), horizon=int(u[k]), cause=j + 1)
    init = sum(pw[w] * F0[w, a, j, k] for w in (0, 1))
    full = sum(pw[w] * F1[w, a, j, k] for w in (0, 1))
    share = cnt[:, a] / cnt.sum(1)          # P(A = a | W = w)
    fact = sum(pw[w] * (share[w] * F1[w, a, j, k] + (1 - share[w]) * F0[w, a, j, k]) for w in (0, 1))
    print(f"arm {a} cause {j+1} t={u[k]:g}: truth {truth:.6f}  initial {init - truth:+.2e}  "
          f"all units tilted {full - truth:+.2e}  factual units only {fact - truth:+.2e}")
