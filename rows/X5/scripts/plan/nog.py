import numpy as np, pop
from pop import ex, lg
from lawS import ipsi_sd
deltas = [0.5, 2.0]; n = 2000
for v in ("S", "S0"):
    L = pop.law_S(v); nu0 = L.truth
    est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas)
    D = pop.ipsi_eif(L, nu0, deltas, est0)
    _, st = pop.ipsi_fit(L, nu0, deltas, target=False, return_state=True)
    G = L.Gtrue; UB, Q2 = st["UB"], st["Q2"]; q1 = UB[:, 1] - UB[:, 0]
    W1w, W2w, W3w = L.Ww; X = np.c_[np.ones(L.nw), W1w, W2w, W3w]; wt = L.pw * G * (1 - G)
    f = {"theta10": q1}
    for d in deltas:
        D2 = (d * G + 1 - G) ** 2; f[f"theta1d[{d}]"] = d * q1 / D2; f[f"theta2d[{d}]"] = d * Q2 / D2
    def resvar(fx):
        beta = pop.wls(X, fx, wt); return np.sum(wt * (fx - X @ beta) ** 2), np.sum(wt * fx ** 2)
    print(f"law {v}: no-g-tilt control, predicted SE ratio = SD(EIF)/SD(actual IC), correct main-effects GLM g")
    for d in deltas:
        for e, (a, b) in {"de": (f"theta2d[{d}]", "theta10"), "ie": (f"theta1d[{d}]", f"theta2d[{d}]"), "te": (f"theta1d[{d}]", "theta10")}.items():
            Dno = D[a][0] - D[b][0]; Hy = D[a][1] - D[b][1]
            vD = np.sum(L.p * (Dno ** 2 + Hy ** 2 * L.vy))
            rv, sv = resvar(f[a] - f[b])
            print(f"   {e}[{d}]  Var(S^A)/Var(D) {sv/vD:.3f}  residual share {rv/vD:.4f}  SE ratio {np.sqrt(vD/(vD-rv)):.4f}")
