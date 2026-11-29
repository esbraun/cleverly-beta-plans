"""Monte Carlo pilot of a robustness cell's own SD (the harness's scale, `standardized_bias_verdict`).

Sample-level static and IPSI TMLE at n = 2000 with fixed nuisance functions (oracle truth for the
correct nuisances, the declared perturbed oracle or the grid limit of the declared wrong GLM for the
wrong ones), pseudo-regressions fitted on the sample (rich polynomial basis when correct, main
effects (p2) or intercept only (p1) when wrong), damped Newton tilts, truncation of the
denominators at 5/(sqrt(n) log n).  Usage: ownsd.py <law> <static|ipsi> "<cells>" [R] [seed]
Prints, per cell and effect: the MC mean error, the own SD, and own SD / efficient SD.
"""
import sys, numpy as np, pop
from pop import ex, lg, wlogit
from lawS import static_eff, static_sd, ipsi_sd, blocks

deltas = [0.5, 2.0]
N = 2000
import os
NOGTILT = os.environ.get("OWN_NOGTILT") == "1"  # M12 arm: skip the IPSI g tilt
BOUND = 5 / (np.sqrt(N) * np.log(N))
GK = float(os.environ.get("OWN_GK", "1.0"))  # g1 = logit g - GK * 2 W1 W2
PSEUDO = os.environ.get("OWN_PSEUDO", "fit")  # "oracle": IPSI pseudo-regressions at their true values
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(20); GH_W = GH_W / GH_W.sum()


def oracle_pseudo(F, d):
    """True u-bar(a, W), Delta-v(a, W), Delta-s(a, W) and q2(W) under the closed-form law, for the
    correct b and q: sums over Z and M1, 20-node Gauss-Hermite over M2."""
    W1, W2, W3 = d["W1"], d["W2"], d["W3"]; n = len(W1)
    zs = (0, 1) if F.hasZ else (0,)
    qz = lambda z, a: (F.q(a, W1, W2, W3) if z else 1 - F.q(a, W1, W2, W3)) if F.hasZ else np.ones(n)
    def given_a(a_m, f):  # E[f(M) | A = a_m, W]
        tot = np.zeros(n)
        for z in zs:
            for m1 in (0, 1):
                pm = F.pm1(a_m, z, W2); pm = pm if m1 else 1 - pm
                mu = F.mu2(a_m, z, m1, W1)
                for x, wt in zip(GH_X, GH_W):
                    tot += qz(z, a_m) * pm * wt * f(m1, mu + x)
        return tot
    u = lambda a: (lambda m1, m2: sum(F.b(a, z, m1, m2, W1, W2, W3) * qz(z, a) for z in zs))
    db = lambda a: (lambda m1, m2: F.b(a, 1, m1, m2, W1, W2, W3) - F.b(a, 0, m1, m2, W1, W2, W3))
    G = F.g(W1, W2, W3)
    UB = np.stack([given_a(a, u(a)) for a in (0, 1)], 1)
    DV = np.stack([given_a(a, db(a)) for a in (0, 1)], 1)
    DS = np.stack([G * given_a(1, db(a)) + (1 - G) * given_a(0, db(a)) for a in (0, 1)], 1)
    du = lambda m1, m2: u(1)(m1, m2) - u(0)(m1, m2)
    Q2 = G * given_a(1, du) + (1 - G) * given_a(0, du)
    return UB, DV, DS, Q2


class LawF:
    def __init__(self, variant):
        c = dict(g=(-.2, .8, -.6, .4), q=[-.4, 1.0, .6, .3], m1=[-.3, .9, .8, -.5], m2=[.5, .6, .4, .3],
                 y=[-.8, .5, .6, .5, .4, .3, .4, -.3, .2])
        self.hasZ = variant != "S0"
        if variant == "Sv":
            c["m2"][1] = 0.0
        if variant == "S0":
            c["m1"][2] = 0.0; c["m2"][1] = 0.0; c["y"][2] = 0.0
        self.c = c

    def g(self, W1, W2, W3):
        g = self.c["g"]; return ex(g[0] + g[1] * W1 + g[2] * W2 + g[3] * W3)

    def q(self, a, W1, W2, W3):
        q = self.c["q"]; return ex(q[0] + q[1] * a + q[2] * W1 + q[3] * W3) if self.hasZ else 0 * W1

    def pm1(self, a, z, W2):
        m = self.c["m1"]; return ex(m[0] + m[1] * a + m[2] * z + m[3] * W2)

    def mu2(self, a, z, m1, W1):
        m = self.c["m2"]; return m[0] * a + m[1] * z + m[2] * m1 + m[3] * W1

    def b(self, a, z, m1, m2, W1, W2, W3):
        y = self.c["y"]
        return ex(y[0] + y[1] * a + y[2] * z + y[3] * m1 + y[4] * m2 + y[5] * a * m2 + y[6] * W1 + y[7] * W2 + y[8] * W3)

    def dens(self, a, z, M1, M2, W1, W2):
        p = self.pm1(a, z, W2); p = np.where(M1 == 1, p, 1 - p)
        return p * np.exp(-(M2 - self.mu2(a, z, M1, W1)) ** 2 / 2)

    def draw(self, n, rng):
        W1, W2 = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n); W3 = rng.binomial(1, .5, n).astype(float)
        A = rng.binomial(1, self.g(W1, W2, W3)).astype(float)
        Z = rng.binomial(1, self.q(A, W1, W2, W3)).astype(float) if self.hasZ else np.zeros(n)
        M1 = rng.binomial(1, self.pm1(A, Z, W2)).astype(float)
        M2 = rng.normal(self.mu2(A, Z, M1, W1), 1.0)
        Y = rng.binomial(1, self.b(A, Z, M1, M2, W1, W2, W3)).astype(float)
        return dict(W1=W1, W2=W2, W3=W3, A=A, Z=Z, M1=M1, M2=M2, Y=Y)

    def truth_arrays(self, d):
        W1, W2, W3, M1, M2 = d["W1"], d["W2"], d["W3"], d["M1"], d["M2"]
        G = self.g(W1, W2, W3)
        Q = np.stack([self.q(a, W1, W2, W3) for a in (0, 1)], 1)
        B = np.stack([np.stack([self.b(a, z, M1, M2, W1, W2, W3) for z in (0, 1)], 1) for a in (0, 1)], 1)
        zs = (0, 1) if self.hasZ else (0,)
        pma = [sum((Q[:, a] if z else 1 - Q[:, a]) * self.dens(a, z, M1, M2, W1, W2) for z in zs) if self.hasZ
               else self.dens(a, 0, M1, M2, W1, W2) for a in (0, 1)]
        h1 = G * pma[1] / (G * pma[1] + (1 - G) * pma[0])
        H = np.stack([1 - h1, h1], 1)
        R = np.ones((len(W1), 2, 2))
        if self.hasZ:
            for a in (0, 1):
                r1 = Q[:, a] * self.dens(a, 1, M1, M2, W1, W2) / pma[a]
                R[:, a, 1], R[:, a, 0] = r1, 1 - r1
        return dict(G=G, Q=Q, B=B, H=H, R=R)


def glm_coefs(Lg):
    """Grid limits of the declared wrong GLMs, as coefficient vectors (same designs as pop.wrong_nuisances)."""
    W1, W2, W3 = Lg.W; W1w, W2w, W3w = Lg.Ww; M1, M2 = Lg.M; one = np.ones(len(Lg.p))
    co = {}
    Xg = np.c_[np.ones(Lg.nw), W2w, W3w]; co["g2"] = wlogit(Xg, Lg.Gtrue, Lg.pw)
    X = np.c_[one, Lg.A, Lg.Z, W1, W2, W3] if Lg.hasZ else np.c_[one, Lg.A, W1, W2, W3]
    co["b2"] = wlogit(X, Lg.by, Lg.p)
    X = np.c_[one, Lg.A, Lg.Z, M1, W1, W2, W3] if Lg.hasZ else np.c_[one, Lg.A, M1, W1, W2, W3]
    co["b3"] = wlogit(X, Lg.by, Lg.p)
    co["h1"] = wlogit(np.c_[one, W1, W2, W3], Lg.A.astype(float), Lg.p)
    co["h2"] = wlogit(np.c_[one, M2, W1, W2, W3], Lg.A.astype(float), Lg.p)
    return co


def apply_version(nu, tag, d, co, hasZ):
    W1, W2, W3, M1, M2 = d["W1"], d["W2"], d["W3"], d["M1"], d["M2"]; one = np.ones(len(W1))
    if tag == "g1": nu["G"] = ex(lg(nu["G"]) - GK * 2 * W1 * W2)
    if tag == "g2": nu["G"] = ex(np.c_[one, W2, W3] @ co["g2"])
    if tag in ("q1", "q2", "q3") and hasZ:
        for a in (0, 1):
            f = {"q1": -1.5 * (2 * a - 1) * one, "q2": 2.0 * (2 * a - 1) * one, "q3": -3.0 * (2 * a - 1) * W1}[tag]
            nu["Q"][:, a] = ex(lg(nu["Q"][:, a]) + f)
    if tag in ("b1", "b1x", "b4"):
        for a in (0, 1):
            for z in (0, 1):
                f = {"b1": 2 * (z - .5) * W1, "b1x": 4 * (z - .5) * W1, "b4": (M2 - .7) * W1}[tag]
                nu["B"][:, a, z] = ex(lg(nu["B"][:, a, z]) + f)
    if tag in ("b2", "b3"):
        for a in (0, 1):
            for z in (0, 1):
                if tag == "b2":
                    X = np.c_[one, a * one, z * one, W1, W2, W3] if hasZ else np.c_[one, a * one, W1, W2, W3]
                else:
                    X = np.c_[one, a * one, z * one, M1, W1, W2, W3] if hasZ else np.c_[one, a * one, M1, W1, W2, W3]
                nu["B"][:, a, z] = ex(X @ co[tag])
    if tag == "h1":
        h1 = ex(np.c_[one, W1, W2, W3] @ co["h1"]); nu["H"] = np.stack([1 - h1, h1], 1)
    if tag == "h2":
        h1 = ex(np.c_[one, M2, W1, W2, W3] @ co["h2"]); nu["H"] = np.stack([1 - h1, h1], 1)
    if tag == "r1" and hasZ:
        for a in (0, 1):
            r1 = ex(lg(nu["R"][:, a, 1]) + 1.5 * (2 * M1 - 1)); nu["R"][:, a, 1], nu["R"][:, a, 0] = r1, 1 - r1
    return nu


def basis(d, A, kind):
    W1, W2, W3 = d["W1"], d["W2"], d["W3"]; one = np.ones(len(W1))
    if kind == "p1":
        return one[:, None]
    if kind == "p2":
        return np.c_[one, W1, W2, W3] if A is None else np.c_[one, A, W1, W2, W3]
    Xw = np.c_[one, W1, W2, W1 ** 2, W2 ** 2, W1 * W2, W1 ** 3, W2 ** 3, W3, W3 * W1, W3 * W2]
    return Xw if A is None else np.c_[Xw, Xw * A[:, None]]


def ls(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def tilt(off, C, y):
    return pop.tilt(off, C, y, np.ones(len(y)) / len(y), iters=200, tol=1e-13)


fl = lambda x: np.maximum(x, BOUND)
gA = lambda G, a: G if a == 1 else 1 - G


def static_est(d, nu, pk, ustyle, hasZ):
    G, Q, B, H, R = (nu[k] for k in "GQBHR")
    A, Z, Y = d["A"], d["Z"], d["Y"]; n = len(A); ii = np.arange(n)
    Ai, Zi = A.astype(int), Z.astype(int)
    XA = basis(d, A, pk); XAa = lambda a: basis(d, a * np.ones(n), pk)
    du = []
    for ap, as_ in blocks:
        if not hasZ:
            du.append(np.zeros(n)); continue
        if ustyle == "plan":
            du.append(XAa(as_) @ ls(XA, B[:, ap, 1] - B[:, ap, 0]))
        else:
            u = []
            for z in (0, 1):
                c1 = gA(G, ap) * (Q[:, ap] if z else 1 - Q[:, ap]) * H[:, as_] / (fl(gA(G, as_)) * fl(R[:, ap, z]) * fl(H[:, ap]))
                X = basis(d, A, pk); m = (A == ap) & (Z == z)
                u.append(X @ ls(X[m], (B[:, ap, z] * c1)[m]) if m.sum() > X.shape[1] else np.zeros(n))
            du.append(u[1] - u[0])
    K = len(blocks)
    if pop.STATIC_TILT == "weighted":  # plan rev 8: per-block single-column weighted tilts
        th = []
        wn = np.ones(n) / n
        for k, (ap, as_) in enumerate(blocks):
            Qk = Q.copy()
            if hasZ:
                sg = np.sign(du[k]); col = (A == ap) * sg
                wt = wn * (A == ap) * np.abs(du[k]) / fl(gA(G, ap))
                if np.any(wt * col != 0):
                    e = pop.tilt(lg(Q[ii, Ai]), col[:, None].astype(float), Z, wt, iters=200, tol=1e-13)[0]
                    Qk[:, ap] = ex(lg(Q[:, ap]) + e * sg)
            ratio = (np.where(Zi == 1, Qk[:, ap], 1 - Qk[:, ap]) / fl(R[ii, ap, Zi])) if hasZ else 1.0
            hy = (A == ap) * ratio * H[:, as_] / fl(H[:, ap]) / fl(gA(G, as_))
            e = pop.tilt(lg(B[ii, Ai, Zi]), (A == ap).astype(float)[:, None], Y, wn * hy, iters=200, tol=1e-13)[0]
            Bk = B.copy(); Bk[:, ap, 0] = ex(lg(B[:, ap, 0]) + e); Bk[:, ap, 1] = ex(lg(B[:, ap, 1]) + e)
            Yt = sum(Bk[:, ap, z] * (Qk[:, ap] if z else 1 - Qk[:, ap]) for z in (0, 1))
            bt = wlogit(XA, Yt, wn)
            V = np.stack([ex(XAa(a) @ bt) for a in (0, 1)], 1)
            col = (A == as_).astype(float)
            e = pop.tilt(lg(V[ii, Ai]), col[:, None], Yt, wn * col / fl(gA(G, as_)), iters=200, tol=1e-13)[0]
            th.append(np.mean(ex(lg(V[:, as_]) + e)))
        return np.array(th)
    Qt = Q.copy()
    if hasZ:
        HZ = np.zeros((K, n, 2))
        for k, (ap, as_) in enumerate(blocks):
            HZ[k, :, ap] = du[k] / fl(gA(G, ap))
        eps = tilt(lg(Q[ii, Ai]), HZ[:, ii, Ai].T, Z)
        Qt = ex(lg(Q) + np.einsum("k,kia->ia", eps, HZ))
    qz = lambda z, a: Qt[:, a] if z else 1 - Qt[:, a]

    def HY(a, z):
        cols = []
        for ap, as_ in blocks:
            if a != ap:
                cols.append(np.zeros(n)); continue
            ratio = qz(z, ap) / fl(R[:, ap, z]) if hasZ else 1.0
            cols.append(ratio * H[:, as_] / fl(H[:, ap]) / fl(gA(G, as_)))
        return np.stack(cols, 1)
    Cobs = np.zeros((n, K))
    for a in (0, 1):
        for z in (0, 1):
            m = (Ai == a) & (Zi == z); Cobs[m] = HY(a, z)[m]
    beta = tilt(lg(B[ii, Ai, Zi]), Cobs, Y)
    Bt = np.stack([np.stack([ex(lg(B[:, a, z]) + HY(a, z) @ beta) for z in (0, 1)], 1) for a in (0, 1)], 1)
    th = []
    for ap, as_ in blocks:
        Yt = sum(Bt[:, ap, z] * qz(z, ap) for z in (0, 1))
        bt = wlogit(XA, Yt, np.ones(n) / n)
        V = np.stack([ex(XAa(a) @ bt) for a in (0, 1)], 1)
        HM = (A == as_) / fl(gA(G, as_))
        e = tilt(lg(V[ii, Ai]), HM[:, None], Yt)[0]
        th.append(np.mean(ex(lg(V[:, as_]) + e / fl(gA(G, as_)))))
    return np.array(th)


def ipsi_est(d, nu, pk, hasZ, max_pass=int(os.environ.get("OWN_MAXPASS", "500"))):
    G, Q, B, H, R = (nu[k].copy() for k in "GQBHR")
    A, Z, Y = d["A"], d["Z"], d["Y"]; n = len(A); ii = np.arange(n); w = np.ones(n) / n
    Ai, Zi = A.astype(int), Z.astype(int)
    XA = basis(d, A, pk); XAa = lambda a: basis(d, a * np.ones(n), pk); XW = basis(d, None, pk)
    qzf = lambda QQ, z, a: QQ[:, a] if z else 1 - QQ[:, a]
    ut = lambda BB, QQ: np.stack([sum(BB[:, a, z] * qzf(QQ, z, a) for z in (0, 1)) for a in (0, 1)], 1)
    U0 = ut(B, Q)
    DVc = ls(XA, B[ii, Ai, 1] - B[ii, Ai, 0]); DV = np.stack([XAa(a) @ DVc for a in (0, 1)], 1)
    DS = np.stack([XW @ ls(XW, B[:, a, 1] - B[:, a, 0]) for a in (0, 1)], 1)
    Q2 = XW @ ls(XW, U0[:, 1] - U0[:, 0])
    bt = wlogit(XA, U0[ii, Ai], w); UB = np.stack([ex(XAa(a) @ bt) for a in (0, 1)], 1)
    if PSEUDO == "oracle":
        UB, DV, DS, Q2 = oracle_pseudo(LawF("S" if hasZ else "S0"), d)
    if not hasZ:
        DV[:] = 0; DS[:] = 0
    gd = lambda GG, dl: dl * GG / (dl * GG + 1 - GG)
    Jd = lambda GG, dl: np.stack([(1 - gd(GG, dl)) / (1 - GG), gd(GG, dl) / GG], 1)
    zs = (0, 1) if hasZ else (0,)

    def gcols(GG, UBB):
        q1 = UBB[:, 1] - UBB[:, 0]; c = [q1]
        for dl in deltas:
            D2 = (dl * GG + 1 - GG) ** 2; c += [dl * q1 / D2, dl * Q2 / D2]
        return np.stack(c, 1)

    def bcols(GG, QQ, a, z):
        rat = qzf(QQ, z, a) / fl(R[:, a, z]) if hasZ else np.ones(n)
        c = [rat]
        for dl in deltas:
            c += [Jd(GG, dl)[:, a] * rat, gA(gd(GG, dl), a) / fl(H[:, a]) * rat]
        return np.stack(c, 1)

    def obs_b(GG, QQ):
        C = np.zeros((n, 1 + 2 * len(deltas)))
        for a in (0, 1):
            for z in zs:
                m = (Ai == a) & (Zi == z); C[m] = bcols(GG, QQ, a, z)[m]
        return C
    ucols = lambda GG: np.stack([np.ones(n)] + [Jd(GG, dl)[ii, Ai] for dl in deltas], 1)
    qcols = lambda GG: np.stack([DV[ii, Ai]] + sum([[Jd(GG, dl)[ii, Ai] * DV[ii, Ai], Jd(GG, dl)[ii, Ai] * DS[ii, Ai]] for dl in deltas], []), 1)
    for it in range(max_pass):
        if not NOGTILT:
            Mc = gcols(G, UB); gam = pop.tilt(lg(G), Mc, A, w, iters=200); G = ex(lg(G) + Mc @ gam)
        Ucur = ut(B, Q)
        Jall = [np.ones((n, 2))] + [Jd(G, dl) for dl in deltas]
        kap = pop.tilt(lg(UB[ii, Ai]), ucols(G), Ucur[ii, Ai], w, iters=200)
        UB = ex(lg(UB) + sum(k * J for k, J in zip(kap, Jall)))
        if hasZ:
            qc = qcols(G); al = pop.tilt(lg(Q[ii, Ai]), qc, Z, w, iters=200)
            # q(1|a,W) at both a: the q columns are functions of (a, W)
            qa = [np.stack([DV[:, a]] + sum([[Jd(G, dl)[:, a] * DV[:, a], Jd(G, dl)[:, a] * DS[:, a]] for dl in deltas], []), 1) for a in (0, 1)]
            Q = np.stack([ex(lg(Q[:, a]) + qa[a] @ al) for a in (0, 1)], 1)
        Cb = obs_b(G, Q); be = pop.tilt(lg(B[ii, Ai, Zi]), Cb, Y, w, iters=200)
        B = np.stack([np.stack([ex(lg(B[:, a, z]) + bcols(G, Q, a, z) @ be) for z in (0, 1)], 1) for a in (0, 1)], 1)
        Ucur = ut(B, Q)
        s = [gcols(G, UB).T @ (w * (A - G)) * (not NOGTILT), ucols(G).T @ (w * (Ucur[ii, Ai] - UB[ii, Ai])),
             obs_b(G, Q).T @ (w * (Y - B[ii, Ai, Zi]))]
        if hasZ:
            s.append(qcols(G).T @ (w * (Z - Q[ii, Ai])))
        if max(np.max(np.abs(x)) for x in s) < 1e-10:
            break
    est = {"theta10": np.mean(UB[:, 1] * G + UB[:, 0] * (1 - G))}
    for dl in deltas:
        g_ = gd(G, dl)
        est[f"theta1d[{dl}]"] = np.mean(UB[:, 1] * g_ + UB[:, 0] * (1 - g_))
        est[f"theta2d[{dl}]"] = np.mean(Ucur[:, 1] * g_ + Ucur[:, 0] * (1 - g_))
    return pop.ipsi_effects(est, deltas), it


if __name__ == "__main__":
    v, fam, cells = sys.argv[1], sys.argv[2], sys.argv[3].split(";")
    R_ = int(sys.argv[4]) if len(sys.argv) > 4 else 300
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    Lg = pop.law_S(v); co = glm_coefs(Lg); F = LawF(v)
    th0 = pop.static_fit(Lg, Lg.truth, blocks); eff0 = static_eff(th0); sd0 = static_sd(Lg, Lg.truth, th0)
    e0 = pop.ipsi_fit(Lg, Lg.truth, deltas); ie0 = pop.ipsi_effects(e0, deltas); isd0 = ipsi_sd(Lg, Lg.truth, e0, deltas)
    truth, effsd = (eff0, sd0) if fam == "static" else (ie0, isd0)
    for cell in cells:
        tags = cell.split("+"); pk = next((t for t in tags if t.startswith("p")), "pc")
        us = "lemma1" if "L1u" in tags else "plan"
        rng = np.random.default_rng(seed)
        errs, its, nfail = {k: [] for k in truth}, [], 0
        for r in range(R_):
            dd = F.draw(N, rng); nu = F.truth_arrays(dd)
            for t in tags:
                if not t.startswith("p") and t != "L1u":
                    nu = apply_version(nu, t, dd, co, F.hasZ)
            try:
                with np.errstate(all="ignore"):
                    if fam == "static":
                        e = static_eff(static_est(dd, nu, pk, us, F.hasZ))
                    else:
                        e, it = ipsi_est(dd, nu, pk, F.hasZ); its.append(it)
                if not all(np.isfinite(e[k]) for k in truth):
                    raise FloatingPointError("non-finite estimate")
            except (np.linalg.LinAlgError, FloatingPointError):
                nfail += 1; continue
            for k in truth:
                errs[k].append(e[k] - truth[k])
        out = f"{v} {fam} {cell:10s} R={R_}"
        for k in truth:
            x = np.array(errs[k]); sd = x.std(ddof=1)
            out += f" | {k}: mean/ownSD {x.mean()/sd:+.3f} ownSD/effSD {sd/effsd[k]:.3f}"
        if its:
            ia = np.array(its)
            cap = int(os.environ.get("OWN_MAXPASS", "500"))
            out += (f" | max passes {max(its)} | at the cap of {cap} {sum(i >= cap - 1 for i in its)}"
                    f" | >=500 passes {sum(i >= 499 for i in its)}"
                    f" | passes p50 {np.median(ia):.0f} p90 {np.quantile(ia, .9):.0f} p99 {np.quantile(ia, .99):.0f}"
                    f" share>=20 {np.mean(ia >= 20):.3f} >=100 {np.mean(ia >= 100):.3f}")
        out += f" | max Newton steps per tilt {max(pop.TILT_NEWTON) if pop.TILT_NEWTON else 0}"
        if pop.TILT_MODE == "engine":
            fl_ = pop.TILT_FAIL
            out += (f" (engine solver, inner cap {pop.ENGINE_INNER}: {len(fl_)} solves,"
                    f" at the cap {sum(f == 'max_iter_reached' for f in fl_)},"
                    f" line search exhausted {sum(f == 'line_search_exhausted' for f in fl_)},"
                    f" non-finite step {sum(f == 'nonfinite_step' for f in fl_)},"
                    f" singular-Hessian notes {sum(f == 'singular_hessian' for f in fl_)})")
            pop.TILT_FAIL.clear()
        pop.TILT_NEWTON.clear(); pop.TILT_SCORES.clear()
        out += f" | failed fits {nfail}"
        print(out, flush=True)
