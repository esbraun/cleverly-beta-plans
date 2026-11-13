"""Prototype: continuous-time EIF of note section 4.1 on the exact discrete PointLaw (ties).

Compares D* built from stratified Nelson-Aalen / Aalen-Johansen fits on the long frame against
the complex-step Gateaux derivative of the law's g-formula, for variants of the tie rules.
"""
import numpy as np
from tests.discrete_law_point_survival import PointLaw, static

law = PointLaw("survival", 3, 2, False, False)
grid = np.array([1.0, 2.0, 3.0])
fr = law.long_frame(grid)
W = fr["W"].to_numpy().astype(int); A = fr["A"].to_numpy().astype(int)
T = fr["time"].to_numpy(); D = fr["event"].to_numpy()
n = len(fr); u = np.unique(T); M = len(u)
first = law.first_row_of()

def fit(cens_excludes_events: bool):
    dL = np.zeros((2, 3, 2, M)); dG = np.zeros((2, 3, M)); pi = np.zeros((2, 3))
    for w in (0, 1):
        for a in range(3):
            s = (W == w) & (A == a)
            pi[w, a] = s.sum() / (W == w).sum()
            for m, um in enumerate(u):
                Y = (s & (T >= um)).sum()
                for l in (1, 2):
                    dL[w, a, l - 1, m] = (s & (T == um) & (D == l)).sum() / Y
                c = (s & (T == um) & (D == 0)).sum()
                Yc = Y - (s & (T == um) & (D > 0)).sum() if cens_excludes_events else Y
                dG[w, a, m] = c / Yc if Yc > 0 else 0.0
    return dL, dG, pi

def eif(dL, dG, pi, astar, j, tk, s_after=True, sc_before=True):
    S = np.cumprod(1 - dL.sum(axis=2), axis=-1)           # S(u) after
    Sm = np.concatenate([np.ones(S.shape[:-1] + (1,)), S[..., :-1]], axis=-1)
    F = np.cumsum(Sm[:, :, None, :] * dL, axis=-1)         # F_l(u)
    Sc = np.cumprod(1 - dG, axis=-1)
    Scm = np.concatenate([np.ones(Sc.shape[:-1] + (1,)), Sc[..., :-1]], axis=-1)
    k = np.searchsorted(u, tk)
    Ss = S if s_after else Sm
    Scs = Scm if sc_before else Sc
    out = np.zeros(n)
    for i in range(n):
        w, a = W[i], A[i]
        plug = F[w, astar, j - 1, k]
        if a == astar:
            for m in range(k + 1):
                if T[i] < u[m]:
                    break
                wt = 1.0 / (pi[w, astar] * Scs[w, astar, m])
                for l in (1, 2):
                    h = (l == j) - (F[w, a, j - 1, k] - F[w, a, j - 1, m]) / Ss[w, a, m]
                    dN = float(T[i] == u[m] and D[i] == l)
                    out[i] += wt * h * (dN - dL[w, a, l - 1, m])
        out[i] += plug
    psi = np.mean([F[w, astar, j - 1, k] for w in W])
    return out - psi

for rule in (True, False):
    dL, dG, pi = fit(rule)
    for (s_after, sc_before) in ((True, True), (False, True), (True, False)):
        worst = 0.0
        for astar in (0, 1):
            for j in (1, 2):
                for h in (1, 2, 3):
                    ref = law.eif(static(astar), horizon=h, cause=j)
                    got = eif(dL, dG, pi, astar, j, float(h), s_after, sc_before)[first]
                    worst = max(worst, np.max(np.abs(got - ref)))
        print(f"censoring risk set excludes tied events={rule}, S(u) after={s_after}, "
              f"Sc(u-)={sc_before}: max |D* - Gateaux| = {worst:.2e}")
