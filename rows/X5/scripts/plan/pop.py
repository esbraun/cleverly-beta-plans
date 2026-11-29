"""Population-level (large-n limit) static and IPSI mediation TMLE on a weighted grid of cells.

A law is a finite weighted set of cells (w, a, z, m) with E[Y | cell] = by and Var[Y | cell] = vy.
Nuisances are arrays: G[w] = P(A=1|w); Q[w,a] = P(Z=1|a,w); B[i,a,z] = b(a,z,M_i,W_i);
H[i,a] = h(a|M_i,W_i); R[i,a,z] = r(z|a,M_i,W_i).  Conditional expectations are p-weighted
group means over cells, so a 'correct' pseudo-regression is the exact conditional mean.
"""
import os
import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from numpy.polynomial.legendre import leggauss

GITER = 200
PITER = 200  # Newton steps per tilt per pass (full backtracking solve)
ex = lambda x: 1 / (1 + np.exp(-x))
lg = lambda p: np.log(p / (1 - p))


class Law:
    pass


# ---------------------------------------------------------------- helpers
def cm(L, f, key):
    """p-weighted conditional mean of a per-cell array, by group key ('w', 'wa', 'waz')."""
    nw = L.nw
    if key == "w":
        gid, k = L.widx, nw
    elif key == "wa":
        gid, k = L.widx * 2 + L.A, 2 * nw
    else:
        gid, k = (L.widx * 2 + L.A) * 2 + L.Z, 4 * nw
    num = np.bincount(gid, L.p * f, minlength=k)
    den = np.bincount(gid, L.p, minlength=k)
    out = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
    return out.reshape({"w": (nw,), "wa": (nw, 2), "waz": (nw, 2, 2)}[key])


def wlogit(X, y, w, off=None, iters=200):
    off = np.zeros(len(y)) if off is None else off
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        mu = ex(off + X @ b)
        g = X.T @ (w * (y - mu))
        Hm = (X * (w * mu * (1 - mu))[:, None]).T @ X
        step = np.linalg.lstsq(Hm, g, rcond=None)[0]
        b += step
        if np.max(np.abs(step)) < 1e-13:
            break
    return b


def wls(X, y, w):
    s = np.sqrt(w)
    return np.linalg.lstsq(X * s[:, None], y * s, rcond=None)[0]


def tilt(off, C, y, w, iters=200, tol=1e-14):
    """Solve sum w C_k (y - expit(off + C beta)) = 0: Newton in a rank-revealed (lstsq) basis,
    with backtracking on the quasi-binomial log-likelihood, as the shipped _newton_logistic
    (fluctuation/iterative.py:1395) does.  `iters` Newton steps at most."""
    if TILT_MODE == "engine":
        # The engine's own solver at the engine's inner cap (ENGINE_INNER, 50 by default).  The
        # Newton steps used are counted through NewtonDetail.observe, which runs once per step.
        _STEPS[0] = 0
        beta, ok, det = _newton_logistic(C, y, off, w, max_iter=min(iters, ENGINE_INNER), tol=max(tol, 1e-13))
        TILT_SCORES.append(float(np.max(np.abs(C.T @ (w * (y - ex(off + C @ beta)))))) if iters > 1 else 0.0)
        TILT_NEWTON.append(_STEPS[0])
        TILT_FAIL.append(det.failure)
        return beta
    beta = np.zeros(C.shape[1])

    def loglik(b):
        eta = off + C @ b
        return np.sum(w * (y * eta - np.logaddexp(0, eta)))
    ll = loglik(beta)
    used = 0
    for used in range(1, iters + 1):
        mu = ex(off + C @ beta)
        sc = C.T @ (w * (y - mu))
        if np.max(np.abs(sc)) < tol:
            break
        J = (C * (w * mu * (1 - mu))[:, None]).T @ C
        step = np.linalg.lstsq(J, sc, rcond=1e-12)[0]
        s = 1.0
        scn = np.max(np.abs(sc))
        for _ in range(60):
            cand = loglik(beta + s * step)
            if cand >= ll - 1e-15 * max(1.0, abs(ll)):
                break
            # The log-likelihood sum can lose the improvement to rounding when its terms are large;
            # a step that lowers the score is then accepted on the score instead.
            if np.max(np.abs(C.T @ (w * (y - ex(off + C @ (beta + s * step)))))) < scn:
                break
            s *= 0.5
        beta = beta + s * step
        llnew = loglik(beta)
        stalled = llnew - ll <= 1e-16 * max(1.0, abs(ll)) and np.max(np.abs(s * step)) < 1e-12 * (1 + np.max(np.abs(beta)))
        ll = llnew
        if stalled:  # converged to machine precision: no further Newton step changes beta
            break
    TILT_SCORES.append(float(np.max(np.abs(C.T @ (w * (y - ex(off + C @ beta)))))) if iters > 1 else 0.0)
    TILT_NEWTON.append(used)  # Newton steps this solve took (the step that found the score solved counts)
    return beta


TILT_SCORES = []
TILT_NEWTON = []
# POP_TILT=engine: every tilt is the engine's own _newton_logistic (fluctuation/iterative.py) at
# the engine's inner cap of 50 (POP_INNER overrides); TILT_NEWTON records the Newton steps each
# solve used and TILT_FAIL its failure code. The default keeps the script's own solver with its
# score-lowering acceptance.
TILT_MODE = os.environ.get("POP_TILT", "score")
TILT_FAIL = []
if TILT_MODE == "engine":
    import sys as _sys
    _sys.path.insert(0, "/home/user/cleverly-tmle/src")
    from cleverly.fluctuation import iterative as _it
    from cleverly.fluctuation.iterative import _newton_logistic
    ENGINE_INNER = int(os.environ.get("POP_INNER", "50"))
    _STEPS = [0]
    _observe = _it.NewtonDetail.observe

    def _counting_observe(self, hessian):
        _STEPS[0] += 1
        return _observe(self, hessian)
    _it.NewtonDetail.observe = _counting_observe


BOUND = None  # lower bound on the denominators g, h, r (static) and h, r (IPSI); None = off


def fl(x):
    return x if BOUND is None else np.maximum(x, BOUND)


def last_tilt_score(off, C, y, w, beta):
    return np.max(np.abs(C.T @ (w * (y - ex(off + C @ beta)))))


def gA(G, a):
    return G if a == 1 else 1 - G


def qz(Q, z, a):
    return Q[:, a] if z == 1 else 1 - Q[:, a]


def Bobs(L, B):
    return B[np.arange(len(L.p)), L.A, L.Z]


# ---------------------------------------------------------------- static
def static_fit(L, nu, blocks, pwrong=False, ustyle="plan", target=True, return_parts=False):
    G, Q, B, H, R = (nu[k] for k in "GQBHR")
    w, A, Z, p = L.widx, L.A, L.Z, L.p
    du = []
    for ap, as_ in blocks:
        if not L.hasZ:
            du.append(np.zeros(L.nw))
            continue
        if ustyle == "plan":
            f = B[:, ap, 1] - B[:, ap, 0]
            if pwrong:
                bt = wls(L.Xwa(A), f, p)
                du.append(L.Xw_a(as_) @ bt)
            else:
                du.append(cm(L, f, "wa")[:, as_])
        else:  # Lemma 1: E[b c | Z=z, A=a', W]
            u = []
            for z in (0, 1):
                c1 = gA(G, ap)[w] * qz(Q, z, ap)[w] * H[:, as_] / (fl(gA(G, as_))[w] * fl(R[:, ap, z]) * fl(H[:, ap]))
                u.append(cm(L, B[:, ap, z] * c1, "waz")[:, ap, z])
            du.append(u[1] - u[0])
    K = len(blocks)
    if STATIC_TILT == "weighted":
        return _static_weighted(L, nu, blocks, du, pwrong, target, return_parts)
    Qt = Q.copy()
    if L.hasZ and target:
        HZ = np.zeros((K, L.nw, 2))
        for k, (ap, as_) in enumerate(blocks):
            HZ[k, :, ap] = du[k] / fl(gA(G, ap))
        C = HZ[:, w, A].T
        eps = tilt(lg(Q[w, A]), C, Z.astype(float), p)
        Qt = ex(lg(Q) + np.einsum("k,kwa->wa", eps, HZ))

    def HY(a, z, QQ):
        cols = []
        for ap, as_ in blocks:
            if a != ap:
                cols.append(np.zeros(len(p)))
                continue
            ratio = qz(QQ, z, ap)[w] / fl(R[:, ap, z]) if L.hasZ else 1.0
            cols.append(ratio * H[:, as_] / fl(H[:, ap]) / fl(gA(G, as_))[w])
        return np.stack(cols, 1)

    Bt = B.copy()
    if target:
        Cobs = np.zeros((len(p), K))
        for a in (0, 1):
            for z in (0, 1) if L.hasZ else (0,):
                m = (A == a) & (Z == z)
                Cobs[m] = HY(a, z, Qt)[m]
        beta = tilt(lg(Bobs(L, B)), Cobs, L.by, p)
        for a in (0, 1):
            for z in (0, 1):
                Bt[:, a, z] = ex(lg(B[:, a, z]) + HY(a, z, Qt) @ beta)
    th, parts = [], []
    for ap, as_ in blocks:
        Yt = sum(Bt[:, ap, z] * qz(Qt, z, ap)[w] for z in (0, 1))
        if pwrong:
            bt = wlogit(L.Xwa(A), Yt, p)
            V = np.stack([ex(L.Xw_a(a) @ bt) for a in (0, 1)], 1)
        else:
            V = cm(L, Yt, "wa")
        Vs = V[:, as_]
        if target:
            HM = (A == as_) / fl(gA(G, as_))[w]
            e = tilt(lg(V[w, A]), HM[:, None], Yt, p)[0]
            Vs = ex(lg(V[:, as_]) + e / fl(gA(G, as_)))
        th.append(np.sum(L.pw * Vs))
        parts.append((Yt, V))
    if return_parts:
        return np.array(th), du, parts, Qt, Bt
    return np.array(th)


# POP_STATIC_TILT=weighted (plan rev 8, 2.3 steps 3, 4 and 7): per-block single-column tilts with
# the clever covariate's magnitude moved into the regression weight.  q: column 1{A=a'} sign(du),
# weight |H_Z|; b: column 1{A=a'}, weight H_Y read at that block's q~; v: column 1{A=a*}, weight
# 1/g(a*|W).  Each block has its own q~_k and b~_k.  The solved scores equal the pooled ones.
STATIC_TILT = os.environ.get("POP_STATIC_TILT", "pooled")


def _static_weighted(L, nu, blocks, du, pwrong, target, return_parts):
    G, Q, B, H, R = (nu[k] for k in "GQBHR")
    w, A, Z, p = L.widx, L.A, L.Z, L.p
    th, parts, Qts, Bts = [], [], [], []
    for k, (ap, as_) in enumerate(blocks):
        Qt = Q.copy()
        if L.hasZ and target:
            sg = np.sign(du[k])
            col = ((A == ap) * sg[w]).astype(float)
            wt = p * (A == ap) * np.abs(du[k][w]) / fl(gA(G, ap))[w]
            if np.any(wt * col != 0):
                e = tilt(lg(Q[w, A]), col[:, None], Z.astype(float), wt)[0]
                Qt[:, ap] = ex(lg(Q[:, ap]) + e * sg)
        Bt = B.copy()
        if target:
            ratio = (np.where(Z == 1, Qt[w, ap], 1 - Qt[w, ap]) / fl(R[np.arange(len(p)), ap, Z])) if L.hasZ else 1.0
            hy = (A == ap) * ratio * H[:, as_] / fl(H[:, ap]) / fl(gA(G, as_))[w]
            col = (A == ap).astype(float)
            e = tilt(lg(Bobs(L, B)), col[:, None], L.by, p * hy)[0]
            for z in (0, 1):
                Bt[:, ap, z] = ex(lg(B[:, ap, z]) + e)
        Yt = sum(Bt[:, ap, z] * qz(Qt, z, ap)[w] for z in (0, 1))
        if pwrong:
            bt = wlogit(L.Xwa(A), Yt, p)
            V = np.stack([ex(L.Xw_a(a) @ bt) for a in (0, 1)], 1)
        else:
            V = cm(L, Yt, "wa")
        Vs = V[:, as_]
        if target:
            col = (A == as_).astype(float)
            e = tilt(lg(V[w, A]), col[:, None], Yt, p * col / fl(gA(G, as_))[w])[0]
            Vs = ex(lg(V[:, as_]) + e)
        th.append(np.sum(L.pw * Vs))
        parts.append((Yt, V)); Qts.append(Qt); Bts.append(Bt)
    if return_parts:
        return np.array(th), du, parts, Qts, Bts
    return np.array(th)


def static_eif(L, nu, blocks, theta, pwrong=False):
    """Per-block (Dno, Hy) of D at nu, centred at theta: D = Dno + Hy (y - b)."""
    _, du, parts, _, _ = static_fit(L, nu, blocks, pwrong=pwrong, target=False, return_parts=True)
    G, Q, B, H, R = (nu[k] for k in "GQBHR")
    w, A, Z, p = L.widx, L.A, L.Z, L.p
    out = []
    for k, (ap, as_) in enumerate(blocks):
        Yt, V = parts[k]
        t6 = (A == ap) / gA(G, ap)[w] * du[k][w] * (Z - Q[w, ap]) if L.hasZ else 0
        t7 = (A == as_) / gA(G, as_)[w] * (Yt - V[w, as_])
        Dno = t6 + t7 + V[w, as_] - theta[k]
        ratio = np.where(Z == 1, Q[w, ap], 1 - Q[w, ap]) / R[np.arange(len(p)), ap, Z] if L.hasZ else 1.0
        Hy = (A == ap) * ratio * H[:, as_] / H[:, ap] / gA(G, as_)[w]
        out.append((Dno, Hy))
    return out


def onestep_bias(L, nu, Dno, Hy):
    """P D(nu) with D uncentred (theta passed as 0): the one-step limit, minus nothing."""
    return np.sum(L.p * (Dno + Hy * (L.by - Bobs(L, nu["B"]))))


def sd_of(L, Dno, Hy, n):
    return np.sqrt(np.sum(L.p * (Dno ** 2 + Hy ** 2 * L.vy)) / n)


# ---------------------------------------------------------------- IPSI
def ipsi_fit(L, nu, deltas, pwrong=False, target=True, tilt_g=True, max_iter=2000, tol=1e-12,
             return_state=False):
    G, Q, B, H, R = (nu[k].copy() for k in "GQBHR")
    w, A, Z, p = L.widx, L.A, L.Z, L.p
    n = len(p)
    Gtrue = L.Gtrue
    zs = (0, 1) if L.hasZ else (0,)

    def ut(BB, QQ):  # u(M, a, W) = sum_z b(a,z,M,W) q(z|a,W), per cell, (n,2)
        return np.stack([sum(BB[:, a, z] * qz(QQ, z, a)[w] for z in (0, 1)) for a in (0, 1)], 1)

    U0 = ut(B, Q)
    # fixed pseudo-regressions from the initial b, q
    fdv = B[np.arange(n), A, 1] - B[np.arange(n), A, 0]
    if pwrong:
        DV = np.stack([L.Xw_a(a) @ wls(L.Xwa(A), fdv, p) for a in (0, 1)], 1)
        DS = np.stack([L.Xw() @ wls(L.Xc(), B[:, a, 1] - B[:, a, 0], p) for a in (0, 1)], 1)
        Q2 = L.Xw() @ wls(L.Xc(), U0[:, 1] - U0[:, 0], p)
        bt = wlogit(L.Xwa(A), U0[np.arange(n), A], p)
        UB = np.stack([ex(L.Xw_a(a) @ bt) for a in (0, 1)], 1)
    else:
        DV = cm(L, fdv, "wa")
        DS = np.stack([cm(L, B[:, a, 1] - B[:, a, 0], "w") for a in (0, 1)], 1)
        Q2 = cm(L, U0[:, 1] - U0[:, 0], "w")
        UB = cm(L, U0[np.arange(n), A], "wa")
    if not L.hasZ:
        DV[:] = 0; DS[:] = 0

    def gd(GG, d):
        return d * GG / (d * GG + 1 - GG)

    def Jd(GG, d):  # (nw,2): g_delta(a|w)/g(a|w)
        return np.stack([(1 - gd(GG, d)) / (1 - GG), gd(GG, d) / GG], 1)

    def gcols(GG, UBB):
        q1 = UBB[:, 1] - UBB[:, 0]
        cols = [q1]
        for d in deltas:
            D2 = (d * GG + 1 - GG) ** 2
            cols += [d * q1 / D2, d * Q2 / D2]
        return np.stack(cols, 1)

    def ucols(GG):
        return np.stack([np.ones((L.nw, 2))] + [Jd(GG, d) for d in deltas], 0)  # (K,nw,2)

    def qcols(GG):
        c = [DV] + sum([[Jd(GG, d) * DV, Jd(GG, d) * DS] for d in deltas], [])
        return np.stack(c, 0)

    def bcols(GG, QQ, a, z):
        rat = (qz(QQ, z, a)[w] / fl(R[:, a, z])) if L.hasZ else np.ones(n)
        c = [rat]
        for d in deltas:
            c += [Jd(GG, d)[w, a] * rat, gA(gd(GG, d), a)[w] / fl(H[:, a]) * rat]
        return np.stack(c, 1)

    def scores(GG, QQ, BB, UBB):
        Ucur = ut(BB, QQ)
        s_g = gcols(GG, UBB).T @ (L.pw * (Gtrue - GG))
        uc = ucols(GG)[:, w, A].T
        s_u = uc.T @ (p * (Ucur[np.arange(n), A] - UBB[w, A]))
        s_q = (qcols(GG)[:, w, A].T.T @ (p * (Z - QQ[w, A]))) if L.hasZ else np.zeros(1)
        Cb = np.zeros((n, 1 + 2 * len(deltas)))
        for a in (0, 1):
            for z in zs:
                m = (A == a) & (Z == z)
                Cb[m] = bcols(GG, QQ, a, z)[m]
        s_b = Cb.T @ (p * (L.by - Bobs(L, BB)))
        return np.concatenate([s_g if tilt_g else [0.0], s_u, s_q, s_b])

    it = 0
    if target:
        for it in range(max_iter):
            if tilt_g:
                GG0 = G.copy()
                gam = tilt(lg(GG0), gcols(G, UB), Gtrue, L.pw, iters=GITER)  # covariates refreshed each outer pass
                G = ex(lg(GG0) + gcols(G, UB) @ gam)
            Ucur = ut(B, Q)
            uc = ucols(G)
            kap = tilt(lg(UB[w, A]), uc[:, w, A].T, Ucur[np.arange(n), A], p, iters=PITER)
            UB = ex(lg(UB) + np.einsum("k,kwa->wa", kap, uc))
            if L.hasZ:
                qc = qcols(G)
                al = tilt(lg(Q[w, A]), qc[:, w, A].T, Z.astype(float), p, iters=PITER)
                Q = ex(lg(Q) + np.einsum("k,kwa->wa", al, qc))
            Cb = np.zeros((n, 1 + 2 * len(deltas)))
            for a in (0, 1):
                for z in zs:
                    m = (A == a) & (Z == z)
                    Cb[m] = bcols(G, Q, a, z)[m]
            be = tilt(lg(Bobs(L, B)), Cb, L.by, p, iters=PITER)
            Bn = B.copy()
            for a in (0, 1):
                for z in (0, 1):
                    Bn[:, a, z] = ex(lg(B[:, a, z]) + bcols(G, Q, a, z) @ be)
            B = Bn
            if np.max(np.abs(scores(G, Q, B, UB))) < tol:
                break
    sc = np.max(np.abs(scores(G, Q, B, UB)))
    Ucur = ut(B, Q)
    est = {"theta10": np.sum(L.pw * (UB[:, 1] * G + UB[:, 0] * (1 - G)))}
    for d in deltas:
        gdd = gd(G, d)
        est[f"theta1d[{d}]"] = np.sum(L.pw * (UB[:, 1] * gdd + UB[:, 0] * (1 - gdd)))
        est[f"theta2d[{d}]"] = np.sum(p * (Ucur[:, 1] * gdd[w] + Ucur[:, 0] * (1 - gdd[w])))
    if return_state:
        return est, dict(G=G, Q=Q, B=B, UB=UB, DV=DV, DS=DS, Q2=Q2, it=it, score=sc)
    est["_iter"], est["_score"] = it, sc
    return est


def ipsi_effects(est, deltas):
    out = {}
    for d in deltas:
        out[f"de[{d}]"] = est[f"theta2d[{d}]"] - est["theta10"]
        out[f"ie[{d}]"] = est[f"theta1d[{d}]"] - est[f"theta2d[{d}]"]
        out[f"te[{d}]"] = est[f"theta1d[{d}]"] - est["theta10"]
    return out


def ipsi_eif(L, nu, deltas, est, pwrong=False):
    """Per-block (Dno, Hy) of D at nu, centred at est; keys theta10, theta1d[d], theta2d[d]."""
    _, st = ipsi_fit(L, nu, deltas, pwrong=pwrong, target=False, return_state=True)
    G, Q, B, H, R = (nu[k] for k in "GQBHR")
    UB, DV, DS, Q2 = st["UB"], st["DV"], st["DS"], st["Q2"]
    w, A, Z, p = L.widx, L.A, L.Z, L.p
    n = len(p)
    U = np.stack([sum(B[:, a, z] * qz(Q, z, a)[w] for z in (0, 1)) for a in (0, 1)], 1)
    rat = (np.where(Z == 1, Q[w, A], 1 - Q[w, A]) / R[np.arange(n), A, Z]) if L.hasZ else np.ones(n)
    zres = (Z - Q[w, A]) if L.hasZ else 0
    q1 = UB[:, 1] - UB[:, 0]
    out = {}
    Dno = DV[w, A] * zres + (U[np.arange(n), A] - UB[w, A]) + q1[w] * (A - G[w]) \
        + (UB[:, 1] * G + UB[:, 0] * (1 - G))[w] - est["theta10"]
    out["theta10"] = (Dno, rat)
    for d in deltas:
        gdd = d * G / (d * G + 1 - G)
        J = np.where(A == 1, gdd[w] / G[w], (1 - gdd[w]) / (1 - G[w]))
        D2 = (d * G + 1 - G) ** 2
        Dno1 = J * DV[w, A] * zres + J * (U[np.arange(n), A] - UB[w, A]) + (d * q1 / D2)[w] * (A - G[w]) \
            + (UB[:, 1] * gdd + UB[:, 0] * (1 - gdd))[w] - est[f"theta1d[{d}]"]
        out[f"theta1d[{d}]"] = (Dno1, J * rat)
        hA = H[np.arange(n), A]
        gdA = np.where(A == 1, gdd[w], 1 - gdd[w])
        Dno2 = J * DS[w, A] * zres + (d * Q2 / D2)[w] * (A - G[w]) \
            + U[:, 1] * gdd[w] + U[:, 0] * (1 - gdd[w]) - est[f"theta2d[{d}]"]
        out[f"theta2d[{d}]"] = (Dno2, gdA / hA * rat)
    return out


# ---------------------------------------------------------------- law S on a quadrature grid
def law_S(variant="S", KW=16, KM=20, contY=False, coef=None):
    """variant: 'S' (confounded), 'Sv' (Z acts on M2 only through M1), 'S0' (no Z),
    'null_iie' (A removed from Z, M1, M2), 'null_ide' (A and A*M2 removed from Y, A from Z)."""
    c = dict(g=(-.2, .8, -.6, .4), q=(-.4, 1.0, .6, .3), m1=(-.3, .9, .8, -.5), m2=(.5, .6, .4, .3),
             y=(-.8, .5, .6, .5, .4, .3, .4, -.3, .2))
    if coef:
        c.update(coef)
    hasZ = variant != "S0"
    q, m1c, m2c, y = list(c["q"]), list(c["m1"]), list(c["m2"]), list(c["y"])
    if variant == "Sv":
        m2c[1] = 0.0
    if variant == "S0":
        m1c[2] = 0.0; m2c[1] = 0.0; y[2] = 0.0
    if variant == "null_iie":
        q[1] = 0.0; m1c[1] = 0.0; m2c[0] = 0.0
    if variant == "null_ide":
        y[1] = 0.0; y[5] = 0.0; q[1] = 0.0
    xg, wg = leggauss(KW); wg = wg / 2
    xm, wm = hermegauss(KM); wm = wm / wm.sum()
    W1w, W2w, W3w = [a.ravel() for a in np.meshgrid(xg, xg, [0, 1], indexing="ij")]
    pw = np.einsum("i,j,k->ijk", wg, wg, [.5, .5]).ravel()
    nw = len(pw)
    gfun = lambda W1, W2, W3: ex(c["g"][0] + c["g"][1] * W1 + c["g"][2] * W2 + c["g"][3] * W3)
    qfun = lambda a, W1, W2, W3: ex(q[0] + q[1] * a + q[2] * W1 + q[3] * W3) if hasZ else 0 * W1
    pm1f = lambda a, z, W1, W2, W3: ex(m1c[0] + m1c[1] * a + m1c[2] * z + m1c[3] * W2)
    mu2f = lambda a, z, m1, W1: m2c[0] * a + m2c[1] * z + m2c[2] * m1 + m2c[3] * W1
    bfun = lambda a, z, m1, m2, W1, W2, W3: ex(y[0] + y[1] * a + y[2] * z + y[3] * m1 + y[4] * m2 + y[5] * a * m2
                                                + y[6] * W1 + y[7] * W2 + y[8] * W3)
    rows = []
    zs = (0, 1) if hasZ else (0,)
    for a in (0, 1):
        for z in zs:
            for m1 in (0, 1):
                for k in range(KM):
                    rows.append((a, z, m1, k))
    rows = np.array(rows)
    nr = len(rows)
    widx = np.repeat(np.arange(nw), nr)
    A, Z, M1, kk = (np.tile(rows[:, j], nw) for j in range(4))
    W1, W2, W3 = W1w[widx], W2w[widx], W3w[widx]
    M2 = mu2f(A, Z, M1, W1) + xm[kk]
    G = gfun(W1w, W2w, W3w)
    gq = lambda zz, a: (qfun(a, W1, W2, W3) if zz == 1 else 1 - qfun(a, W1, W2, W3))
    pa = np.where(A == 1, G[widx], 1 - G[widx])
    pz = np.where(Z == 1, qfun(A, W1, W2, W3), 1 - qfun(A, W1, W2, W3))
    pm = pm1f(A, Z, W1, W2, W3); pm = np.where(M1 == 1, pm, 1 - pm)
    p = pw[widx] * pa * pz * pm * wm[kk]
    L = Law()
    L.nw, L.pw, L.widx, L.A, L.Z, L.p, L.hasZ = nw, pw, widx, A, Z, p, hasZ
    L.W = (W1, W2, W3); L.Ww = (W1w, W2w, W3w); L.M = (M1, M2)
    L.by = bfun(A, Z, M1, M2, W1, W2, W3)
    L.vy = L.by * (1 - L.by) / (5.0 if contY else 1.0)
    L.Gtrue = G

    def dens(a, z):  # p(M1, M2 | a, z, W) at the cell's M
        pmm = pm1f(a, z, W1, W2, W3); pmm = np.where(M1 == 1, pmm, 1 - pmm)
        return pmm * np.exp(-(M2 - mu2f(a, z, M1, W1)) ** 2 / 2)
    pma = [sum(gq(zz, a) * dens(a, zz) for zz in zs) if hasZ else dens(a, 0) for a in (0, 1)]
    Ga = [1 - G[widx], G[widx]]
    h1 = Ga[1] * pma[1] / (Ga[1] * pma[1] + Ga[0] * pma[0])
    Hh = np.stack([1 - h1, h1], 1)
    Rr = np.ones((len(p), 2, 2))
    if hasZ:
        for a in (0, 1):
            r1 = gq(1, a) * dens(a, 1) / pma[a]
            Rr[:, a, 1], Rr[:, a, 0] = r1, 1 - r1
    Bb = np.stack([np.stack([bfun(a, z, M1, M2, W1, W2, W3) for z in (0, 1)], 1) for a in (0, 1)], 1)
    Qq = np.stack([qfun(a, W1w, W2w, W3w) for a in (0, 1)], 1)
    L.truth = dict(G=G, Q=Qq, B=Bb, H=Hh, R=Rr)
    one = np.ones(len(p))
    L.Xwa = lambda AA: np.c_[one, AA, W1, W2, W3]
    L.Xc = lambda: np.c_[one, W1, W2, W3]
    L.Xw_a = lambda a: np.c_[np.ones(nw), a * np.ones(nw), W1w, W2w, W3w]
    L.Xw = lambda: np.c_[np.ones(nw), W1w, W2w, W3w]
    return L


def wrong_nuisances(L, which, strong=""):
    """Large-n limits of the declared wrong learners on law S; `which` is a set of g,q,h,r,b.
    A letter in `strong` selects the strong variant: g, q constant; b reads (A, Z, W) only;
    h reads W only; r reads (A, W) only."""
    nu = {k: v.copy() for k, v in L.truth.items()}
    W1, W2, W3 = L.W; W1w, W2w, W3w = L.Ww; M1, M2 = L.M
    one = np.ones(len(L.p))
    if "g" in which and "g" in strong:
        nu["G"] = np.full(L.nw, np.sum(L.pw * L.Gtrue))
        which = set(which) - {"g"}
    if "q" in which and "q" in strong and L.hasZ:
        nu["Q"] = np.full((L.nw, 2), np.sum(L.p * L.Z))
        which = set(which) - {"q"}
    if "b" in which and "b" in strong:
        cols = lambda a, z: np.c_[one, a * one, z * one, W1, W2, W3] if L.hasZ else np.c_[one, a * one, W1, W2, W3]
        bt = wlogit(cols(L.A, L.Z), L.by, L.p)
        nu["B"] = np.stack([np.stack([ex(cols(a, z) @ bt) for z in (0, 1)], 1) for a in (0, 1)], 1)
        which = set(which) - {"b"}
    if "h" in which and "h" in strong:
        X = np.c_[one, W1, W2, W3]
        h1 = ex(X @ wlogit(X, L.A.astype(float), L.p))
        nu["H"] = np.stack([1 - h1, h1], 1)
        which = set(which) - {"h"}
    if "r" in which and "r" in strong and L.hasZ:
        X = lambda a: np.c_[one, a * one, W1, W2, W3]
        bt = wlogit(X(L.A), L.Z.astype(float), L.p)
        for a in (0, 1):
            r1 = ex(X(a) @ bt)
            nu["R"][:, a, 1], nu["R"][:, a, 0] = r1, 1 - r1
        which = set(which) - {"r"}
    if "g" in which:  # drop W1
        Xg = np.c_[np.ones(L.nw), W2w, W3w]
        nu["G"] = ex(Xg @ wlogit(Xg, L.Gtrue, L.pw))
    if "q" in which and L.hasZ:  # drop A
        X = np.c_[one, W1, W3]
        bt = wlogit(X, L.Z.astype(float), L.p)
        qq = ex(np.c_[np.ones(L.nw), W1w, W3w] @ bt)
        nu["Q"] = np.stack([qq, qq], 1)
    if "b" in which:  # drop M2 and A*M2
        cols = lambda a, z: np.c_[one, a * one, z * one, M1, W1, W2, W3] if L.hasZ else np.c_[one, a * one, M1, W1, W2, W3]
        bt = wlogit(cols(L.A, L.Z), L.by, L.p)
        nu["B"] = np.stack([np.stack([ex(cols(a, z) @ bt) for z in (0, 1)], 1) for a in (0, 1)], 1)
    if "h" in which:  # drop M1
        X = np.c_[one, M2, W1, W2, W3]
        h1 = ex(X @ wlogit(X, L.A.astype(float), L.p))
        nu["H"] = np.stack([1 - h1, h1], 1)
    if "r" in which and L.hasZ:  # drop M1
        X = lambda a: np.c_[one, a * one, M2, W1, W2, W3]
        bt = wlogit(X(L.A), L.Z.astype(float), L.p)
        for a in (0, 1):
            r1 = ex(X(a) @ bt)
            nu["R"][:, a, 1], nu["R"][:, a, 0] = r1, 1 - r1
    return nu
