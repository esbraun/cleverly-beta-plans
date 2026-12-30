"""Log-ratio slope over units with the centred risk columns: bias, coverage, spread, gap to unit 1.
Law and nuisance settings of units_rule.py; plug-in interval of the targeted fit.  argv: draws seed"""
import sys, numpy as np, units_rule as r
from scipy.special import expit, logit
from collections import defaultdict
W, S, F = r.W, r.S, r.F; phi = np.column_stack([np.ones(W), S])
def change(c, h):
    small = abs(h) < 1
    return np.where(small, np.log1p(expit(c) * np.expm1(np.where(small, h, 0.))), np.logaddexp(0, c + h) - np.logaddexp(0, c))
def fit(p, n, units, how_q, how_g):
    na = p.sum(2); nw = na.sum(1); y = p[:, :, 1] / na
    q0 = r.WRONG_Q if how_q == "wrong" else np.column_stack([expit(F @ r.newton(F, na[:, a], y[:, a], 0.)) for a in (0, 1)])
    g1 = {"known": r.G, "wrong": r.WRONG_G}.get(how_g)
    if g1 is None: g1 = expit(F @ r.newton(F, nw, na[:, 1] / nw, 0.))
    g = np.column_stack([1 - g1, g1]); off = logit(q0.T.ravel()); m = np.concatenate([na[:, 0], na[:, 1]]); yy = np.concatenate([y[:, 0], y[:, 1]])
    mid = nw @ S; sd = np.sqrt(nw @ (S - mid)**2); out = []
    for u in units:
        up, dn = change(u * mid, u * (S - mid)) / (u * sd), change(-u * mid, -u * (S - mid)) / (u * sd)
        q = q0; beta = None
        for _ in range(300):
            tot = q.sum(1); new = r.newton(phi, nw * tot, q[:, 1] / tot, 0.)
            if beta is not None and abs(new - beta).max() < 1e-10: break
            beta = new; e = expit(phi @ beta); one, z = np.ones(W), np.zeros(W)
            R, T = np.column_stack([one, z, up, e, S * e]), np.column_stack([z, one, dn, e - 1, S * (e - 1)])
            _, d, V = np.linalg.svd(np.concatenate([R, T]) * np.sqrt(np.tile(nw, 2))[:, None], full_matrices=False)
            M = V[d > 1e-10 * d[0]].T / d[d > 1e-10 * d[0]]
            b = r.newton(np.concatenate([(R @ M) / g[:, :1], (T @ M) / g[:, 1:]]), m, yy, off)
            q = expit(off + np.concatenate([(R @ M) / g[:, :1], (T @ M) / g[:, 1:]]) @ b).reshape(2, W).T
        else: raise ArithmeticError(u)
        J = phi.T @ ((nw * q.sum(1) * e * (1 - e))[:, None] * phi); h = -np.linalg.solve(J, phi.T)[1]; a = np.column_stack([e, e - 1])
        ic = h[:, None, None] * ((q * a).sum(1)[:, None, None] + a[:, :, None] * (np.arange(2) - q[:, :, None]) / g[:, :, None])
        out.append((beta[1], np.sqrt((p * ic**2).sum() / n)))
    return out
if __name__ == "__main__":
    R, seed = int(sys.argv[1]), int(sys.argv[2]); units = (1e-12, 1e-2, 1., 10., 1e12)
    truth = r.newton(phi, r.Q.sum(1), r.Q[:, 1] / r.Q.sum(1), 0.)[1]
    for how in (("fitted", "fitted"), ("wrong", "known"), ("wrong", "fitted")):
        for n in (1000, 4000):
            rng = np.random.default_rng([381, 4, n, seed]); keep = []
            for c in rng.multinomial(n, r.P.ravel(), size=R).reshape(-1, W, 2, 2) / n:
                try: keep.append(fit(c, n, units, *how))
                except Exception as x: print("fail", how, n, type(x).__name__, x)
            np.save(f"cov_{how[0]}_{how[1]}_{n}_{seed}.npy", np.array(keep) - [truth, 0])
