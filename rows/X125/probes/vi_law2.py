"""Binary-outcome version of the probe law, with exact truths and exact IC covariance."""
from __future__ import annotations
import itertools
import numpy as np
import pandas as pd
from scipy.special import expit

class Law:
    def __init__(self, name, b, beta, beta_z, J, K, *, a=None, c=None, a_z=-0.3, c_z=0.4,
                 d_z=(0.0, 0.0, -0.5), b0=-0.4, gamma=0.8):
        self.name, self.b = name, b
        self.beta, self.beta_z = np.asarray(beta, float), float(beta_z)
        self.J, self.K = np.asarray(J, float), np.asarray(K, float)
        self.a = np.zeros(b) if a is None else np.asarray(a, float)
        self.c = np.full(b, 0.5) if c is None else np.asarray(c, float)
        self.a_z, self.c_z, self.d_z, self.b0, self.gamma = a_z, c_z, np.array(d_z), b0, gamma
        xs = np.array(list(itertools.product((0, 1), repeat=b)), dtype=float)
        self.states = np.vstack([np.column_stack([xs, np.full(len(xs), z)]) for z in (0, 1, 2)])
        self.x = self.states[:, :b]; self.z = self.states[:, b].astype(int)
        S = len(self.states); nb = 2 ** b
        # partner indices: flip x_j ; set z=c
        idx = np.arange(S)
        xi = idx % nb; zi = idx // nb
        self.flip = np.stack([zi * nb + (xi ^ (1 << (b - 1 - j))) for j in range(b)], 1)
        self.zset = np.stack([c * nb + xi for c in range(3)], 1)
        self.names = [f"X{j+1}" for j in range(b)] + ["Z:1", "Z:2"]

    def probs(self, w):
        x, z = self.x, self.z
        const = (x @ self.a + z * self.a_z + self.d_z[z]
                 + 0.5 * np.einsum("sj,jk,sk->s", x, self.J, x) + (x @ self.K) * z)
        slope = x @ self.c + z * self.c_z
        e = const[None, :] + np.asarray(w)[:, None] * slope[None, :]
        e -= e.max(1, keepdims=True); p = np.exp(e)
        return p / p.sum(1, keepdims=True)

    def eta(self, w):
        return self.b0 + self.x @ self.beta + self.beta_z * self.z + self.gamma * w

    def sample(self, n, rng):
        w = rng.normal(size=n); p = self.probs(w)
        u = rng.random(n)
        k = np.minimum((p.cumsum(1) < u[:, None]).sum(1), len(self.states) - 1)
        s = self.states[k]
        eta = self.b0 + s[:, :self.b] @ self.beta + self.beta_z * s[:, self.b] + self.gamma * w
        y = rng.binomial(1, expit(eta))
        f = pd.DataFrame(s[:, :self.b].astype(int), columns=self.names[:self.b])
        f["Z"] = s[:, self.b].astype(int); f["W"] = w; f["Y"] = y
        return f

    def exact(self, n_quad=40):
        nodes, wts = np.polynomial.hermite_e.hermegauss(n_quad); wts = wts / wts.sum()
        m = len(self.names); b = self.b
        psi = np.zeros(m); EHH = np.zeros((m, m)); Eplug = np.zeros(m); Eplug2 = np.zeros((m, m))
        gmin = 1.0
        for wq, wt in zip(nodes, wts):
            p = self.probs([wq])[0]
            Q = expit(self.eta(wq))
            H = np.zeros((len(p), m)); P = np.zeros((len(p), m))
            for j in range(b):
                pf = p[self.flip[:, j]]
                on = self.x[:, j] == 1
                g = np.where(on, p / (p + pf), pf / (p + pf))  # P(X_j=1|rest)
                gmin = min(gmin, g.min(), (1 - g).min())
                H[:, j] = np.where(on, 1 / g, -1 / (1 - g))
                Qf = Q[self.flip[:, j]]
                P[:, j] = np.where(on, Q - Qf, Qf - Q)
            pz = p[self.zset]; gz = pz / pz.sum(1, keepdims=True)
            gmin = min(gmin, gz.min())
            Qz = Q[self.zset]
            for col, cc in ((b, 1), (b + 1, 2)):
                H[:, col] = (self.z == cc) / gz[:, cc] - (self.z == 0) / gz[:, 0]
                P[:, col] = Qz[:, cc] - Qz[:, 0]
            v = Q * (1 - Q)
            EHH += wt * (H * (p * v)[:, None]).T @ H
            Eplug += wt * p @ P
            Eplug2 += wt * (P * p[:, None]).T @ P
        psi = Eplug
        cov = EHH + Eplug2 - np.outer(psi, psi)
        return psi, cov, gmin

def bh(p, q):
    m = p.shape[-1]
    o = np.sort(p, axis=-1)
    thr = q * np.arange(1, m + 1) / m
    ok = o <= thr
    k = np.where(ok.any(-1), m - np.argmax(ok[..., ::-1], -1), 0)
    cut = np.where(k > 0, np.take_along_axis(o, np.maximum(k - 1, 0)[..., None], -1)[..., 0], -1)
    return p <= cut[..., None]

def oracle(psi, cov, n, qs=(0.05, 0.10), draws=400_000, seed=0, null_tol=1e-12):
    from scipy.stats import norm
    sd = np.sqrt(np.diag(cov)); R = cov / np.outer(sd, sd)
    mu = psi / (sd / np.sqrt(n))
    rng = np.random.default_rng(seed)
    Zs = rng.multivariate_normal(mu, R, size=draws, method="cholesky")
    pv = 2 * norm.sf(np.abs(Zs))
    null = np.abs(psi) < null_tol
    m = len(psi); cm = np.sum(1 / np.arange(1, m + 1))
    out = {}
    for q in qs:
        for label, qq in (("BH", q), ("BY", q / cm), ("unadjusted", None)):
            rej = (pv <= q) if qq is None else bh(pv, qq)
            V = rej[:, null].sum(1); Rn = rej.sum(1)
            fdp = np.where(Rn > 0, V / np.maximum(Rn, 1), 0.0)
            pw = rej[:, ~null].mean(0) if (~null).any() else np.array([])
            out[(label, q)] = dict(FDR=fdp.mean(), FWER=(V > 0).mean(), P_fdp_gt_2q=(fdp > 2*q).mean(),
                                    power=pw.round(3).tolist())
    return mu, R, out

def propensity_quantiles(law, n=20000, seed=0, qs=(0.0, 0.001, 0.01)):
    """Quantiles of every candidate's conditional propensity of its observed and other levels."""
    rng = np.random.default_rng(seed)
    w = rng.normal(size=n); p = law.probs(w)
    u = rng.random(n); k = np.minimum((p.cumsum(1) < u[:, None]).sum(1), len(law.states) - 1)
    rows = np.arange(n); vals = []
    for j in range(law.b):
        pk = p[rows, k]; pf = p[rows, law.flip[k, j]]
        g = pk / (pk + pf); vals.append(np.minimum(g, 1 - g))
    pz = p[rows[:, None], law.zset[k]]; gz = pz / pz.sum(1, keepdims=True)
    vals.append(gz.min(1))
    v = np.concatenate(vals)
    return [float(np.quantile(v, q)) for q in qs]
