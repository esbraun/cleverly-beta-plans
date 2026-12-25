"""Findings 1, 9, 12: Gaussian limit at the level of blocks. python splits.py splits|clusters
A block is one of J equal parts of the rows (or one cluster); each holds effect errors in G cells of the covariates, each cell with its own rule."""
import sys, numpy as np
from scipy.stats import t as tq, norm
rng = np.random.default_rng(5)
def fit(M0, Z, dl, at, V):
    """M0, Z: B x J x G block means (sum over blocks of var = fold units). dl: effect in fold-SE units. returns rule per block, errors, C"""
    B, J, G = Z.shape; m = J // V; E = np.eye(V)[at]                      # J x V
    Zf = np.einsum("bjg,jv->bvg", Z, E) / m; M0f = np.einsum("bjg,jv->bvg", M0, E) / m; S = Zf.sum(1)
    d = (S[:, None] - Zf + (V - 1) * dl > 0) * 1.
    duv = (S[:, None, None] - Zf[:, :, None] - Zf[:, None, :] + (V - 2) * dl > 0) * 1.
    T = ((d[:, :, None] - duv) * (Zf + dl)[:, :, None]).sum(-1); T *= 1 - np.eye(V)
    return d, (d * Zf).sum((1, 2)) / V, M0f.sum((1, 2)) / V, np.sum(T * T.transpose(0, 2, 1), (1, 2)) / V**2, np.sum(T * T, (1, 2)) / V**2
z = 1.959964
if sys.argv[1] == "splits":
    print("V G delta R | target need added(clipped) today plan square | meanSE/sd today plan | len plan square")
    for V, J in ((3, 60), (10, 100)):
        for G in (1, 4):
            for dl in (0, .35, 1.) if V == 3 else (0, .35):
                m = J // V; acc = {R: [] for R in (1, 5, 20)}
                for _ in range(8):
                    B = 1500; M0 = rng.normal(size=(B, J, G)) * np.sqrt(m / 2); M1 = rng.normal(size=(B, J, G)) * np.sqrt(m / 2); Z = M1 - M0   # fold mean of Z has variance 1
                    A = np.zeros((B, J, G)); er = np.zeros(B); C = np.zeros(B); Q = np.zeros(B)
                    for R in range(1, 21):
                        at = rng.permutation(J) % V; d, e, e0, c, q = fit(M0, Z, dl, at, V); A += d[:, at]; er += e; C += c; Q += q
                        if R in acc:
                            a = A / R; acc[R].append(np.column_stack([er / R, e0, np.sum(a * a, (1, 2)) * m / J**2, np.sum(.5 - a + a * a, (1, 2)) * m / J**2, C / R, Q / R]))
                for R, x in acc.items():
                    e, e0, vn, vv, C, Q = np.concatenate(x).T
                    for nm, er, v in (("value", e + e0, vv), ("none", e, vn)):
                        k = v > 1e-12; w = v + np.maximum(C, 0) * k; s = v + Q * k; cov = lambda u: np.where(k, er**2 <= 3.8415 * u, True).mean()
                        print(f"{V} {G} {dl} {R:2} | {nm} {np.mean(er[k]**2)/v[k].mean()-1:.2f} {np.mean((w-v)[k])/v[k].mean():.2f} {cov(v):.3f} {cov(w):.3f} {cov(s):.3f} | {np.sqrt(v).mean()/er.std():.3f} {np.sqrt(w).mean()/er.std():.3f} | {np.sqrt(w).mean()/np.sqrt(v).mean():.2f} {np.sqrt(s).mean()/np.sqrt(v).mean():.2f}", flush=True)
else:
    print("J V G delta | value: today, plan at t(J-V); with exact block variance and z: today, plan || copies: Sidak joint coverage plan for S = 2, 5 (exact variance)")
    for J, V in ((30, 10), (30, 5), (200, 10)):
        m = J // V
        for G in (1, 4):
            for dl in (0, .35, 1.):
                o = []
                for _ in range(20):
                    B = 2000; M0 = rng.normal(size=(B, J, G)) * np.sqrt(m / 2); Z = rng.normal(size=(B, J, G)) * np.sqrt(m / 2) - M0; at = np.arange(J) % V
                    d, e, e0, C, Q = fit(M0, Z, dl, at, V); cur = (M0 + d[:, at] * Z).sum(-1); E = np.eye(V)[at]; fm = cur @ E / m; v = np.sum((cur - fm[:, at])**2, 1) / m**2 / V**2 * m / (m - 1); vx = G / 2 / V
                    fixed = (M0.sum(-1)).mean(1); fr = M0.sum(-1); vf = np.sum((fr - (fr @ E / m)[:, at])**2, 1) / m**2 / V**2 * m / (m - 1)
                    o.append(np.column_stack([e + e0, v, C, 0 * v + vx, fixed, vf]))
                e, v, C, vx, fx, vf = np.concatenate(o).T; q = tq.ppf(.975, J - V); C = np.maximum(C, 0); f = lambda w, c: np.mean(e**2 <= c * c * w)
                j = [f(vx + C, norm.ppf(.5 + .5 * .95**(1 / S)))**S for S in (2, 5)]
                print(J, V, G, dl, f"| {f(v, q):.3f} {f(v + C, q):.3f} | {f(vx, z):.3f} {f(vx + C, z):.3f} | fixed rule at t: {np.mean(fx**2 <= q*q*vf):.3f} || {j[0]:.3f} {j[1]:.3f}", flush=True)
