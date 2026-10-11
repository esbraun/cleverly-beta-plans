"""X26 planning probe: population curves of the plug-in nu^2 at the truth.

Independent numpy only. Compares the stacked plug-in curve, the curve without the
mechanism term (the drop-gamma control), and the doubly robust curve, on the two study laws.
Reports the SD ratio of each control to the stacked curve for the nu^2 cells and the
bound-end cells, at the RM22 strength and at a larger one.
"""

import numpy as np
from scipy.special import expit, softmax

rng = np.random.default_rng(1)
N = 2_000_000


def bound_ratio(theta_ic, psi_nu2, psi_nu2_ctl, nu2, sigma2, eps, strength):
    s = np.sqrt(sigma2 * nu2)
    psi_s2 = eps**2 - sigma2
    out = {}
    for end, sign in (("lower", -1), ("upper", 1)):
        good = theta_ic + sign * strength * (sigma2 * psi_nu2 + nu2 * psi_s2) / (2 * s)
        bad = theta_ic + sign * strength * (sigma2 * psi_nu2_ctl + nu2 * psi_s2) / (2 * s)
        out[end] = np.std(bad) / np.std(good)
    return out


def binary():
    w = rng.normal(size=(N, 4))
    eta = 0.3 * w[:, 0] - 0.2 * w[:, 1] + 0.1 * w[:, 2]
    g = expit(eta)
    a = (rng.uniform(size=N) < g).astype(float)
    eps = rng.normal(size=N)
    x = np.column_stack([np.ones(N), w])
    jac = (x * (g * (1 - g))[:, None]).T @ x / N
    score = x * (a - g)[:, None]
    p = a.mean()
    res = {}
    for name in ("ate", "att", "atc"):
        if name == "ate":
            alpha = a / g - (1 - a) / (1 - g)
            dalpha = -a / g**2 - (1 - a) / (1 - g) ** 2
            m = 1 / g + 1 / (1 - g)
            share = 0.0
        elif name == "att":
            alpha = (a - (1 - a) * g / (1 - g)) / p
            dalpha = -(1 - a) / ((1 - g) ** 2 * p)
            m = a / p * (1 / p)  # m(O, alpha) = 1{A=1}/p * (alpha(1,W) - alpha(0,W)); alpha(1,W)=1/p, alpha(0,W) = -g/((1-g)p)
            m = a / p * (1 / p + g / ((1 - g) * p))
            share = None
        else:
            alpha = (a * (1 - g) / g - (1 - a)) / (1 - p)
            dalpha = -a / (g**2 * (1 - p))
            m = (1 - a) / (1 - p) * ((1 - g) / (g * (1 - p)) + 1 / (1 - p))
            share = None
        nu2 = np.mean(alpha**2)
        d = np.mean((2 * alpha * dalpha * g * (1 - g))[:, None] * x, axis=0)
        gamma_term = score @ np.linalg.solve(jac, d)
        if name == "att":
            share_term = -2 * nu2 * (a - p) / p
        elif name == "atc":
            share_term = -2 * nu2 * ((1 - a) - (1 - p)) / (1 - p)
        else:
            share_term = 0.0
        plug = alpha**2 - nu2 + gamma_term + share_term
        ctl = alpha**2 - nu2 + share_term
        dr_nu2 = np.mean(2 * m - alpha**2)
        dr = 2 * m - alpha**2 - dr_nu2 + share_term
        theta_ic = alpha * eps
        res[name] = dict(
            nu2=nu2,
            dr_nu2=dr_nu2,
            sd_plug=np.std(plug),
            sd_ctl=np.std(ctl),
            sd_dr=np.std(dr),
            ratio_nu2=np.std(ctl) / np.std(plug),
            bound_rm22=bound_ratio(theta_ic, plug, ctl, nu2, 1.0, eps, np.sqrt(0.5 * 0.3 / 0.7)),
            bound_big=bound_ratio(theta_ic, plug, ctl, nu2, 1.0, eps, np.sqrt(0.9 * 0.9 / 0.1)),
        )
    return res


def multi(c=((0.8, -0.4), (-0.5, 0.8)), icpt=(0.0, 0.0)):
    w = rng.normal(size=(N, 3))
    logits = np.column_stack([np.zeros(N), icpt[0] + c[0][0] * w[:, 0] + c[0][1] * w[:, 1], icpt[1] + c[1][0] * w[:, 0] + c[1][1] * w[:, 1]])
    g = softmax(logits, axis=1)
    u = rng.uniform(size=N)
    arm = (u[:, None] > np.cumsum(g, axis=1)).sum(axis=1)
    ind = np.eye(3)[arm]
    eps = rng.normal(size=N)
    x = np.column_stack([np.ones(N), w])
    d_x = x.shape[1]
    # reference parameterization, reference class 0: theta = (theta_1, theta_2)
    k1 = 2
    jac = np.zeros((k1 * d_x, k1 * d_x))
    for m_ in range(k1):
        for l_ in range(k1):
            wgt = g[:, m_ + 1] * ((m_ == l_) - g[:, l_ + 1])
            jac[m_ * d_x:(m_ + 1) * d_x, l_ * d_x:(l_ + 1) * d_x] = (x * wgt[:, None]).T @ x / N
    score = np.concatenate([x * (ind[:, m_ + 1] - g[:, m_ + 1])[:, None] for m_ in range(k1)], axis=1)
    # dg_j / dtheta_m = g_j (delta_jm - g_m) x
    def dg(j):
        return np.concatenate([(g[:, j] * ((j == m_ + 1) - g[:, m_ + 1]))[:, None] * x for m_ in range(k1)], axis=1)

    shares = ind.mean(axis=0)
    res = {}
    for name, (aa, bb) in {"ey[1]": (1, None), "ate[2 vs 0]": (2, 0), "att[2 vs 0]": (2, 0), "atc[1 vs 0]": (1, 0)}.items():
        if name.startswith("ey"):
            alpha = ind[:, aa] / g[:, aa]
            grad = (-ind[:, aa] / g[:, aa] ** 2)[:, None] * dg(aa)
            share_term = 0.0
        elif name.startswith("ate"):
            alpha = ind[:, aa] / g[:, aa] - ind[:, bb] / g[:, bb]
            grad = (-ind[:, aa] / g[:, aa] ** 2)[:, None] * dg(aa) + (ind[:, bb] / g[:, bb] ** 2)[:, None] * dg(bb)
            share_term = 0.0
        elif name.startswith("att"):
            p = shares[aa]
            alpha = (ind[:, aa] - ind[:, bb] * g[:, aa] / g[:, bb]) / p
            grad = (-ind[:, bb] / (g[:, bb] * p))[:, None] * dg(aa) + (ind[:, bb] * g[:, aa] / (g[:, bb] ** 2 * p))[:, None] * dg(bb)
            share_term = None
        else:
            p = shares[bb]
            alpha = (ind[:, aa] * g[:, bb] / g[:, aa] - ind[:, bb]) / p
            grad = (ind[:, aa] / (g[:, aa] * p))[:, None] * dg(bb) + (-ind[:, aa] * g[:, bb] / (g[:, aa] ** 2 * p))[:, None] * dg(aa)
            share_term = None
        nu2 = np.mean(alpha**2)
        d = np.mean(2 * alpha[:, None] * grad, axis=0)
        gamma_term = score @ np.linalg.solve(jac, d)
        if name.startswith("att"):
            share_term = -2 * nu2 * (ind[:, aa] - shares[aa]) / shares[aa]
        elif name.startswith("atc"):
            share_term = -2 * nu2 * (ind[:, bb] - shares[bb]) / shares[bb]
        plug = alpha**2 - nu2 + gamma_term + share_term
        ctl = alpha**2 - nu2 + share_term
        theta_ic = alpha * eps
        res[name] = dict(
            nu2=nu2,
            sd_plug=np.std(plug),
            sd_ctl=np.std(ctl),
            ratio_nu2=np.std(ctl) / np.std(plug),
            bound_rm22=bound_ratio(theta_ic, plug, ctl, nu2, 1.0, eps, np.sqrt(0.5 * 0.3 / 0.7)),
            bound_big=bound_ratio(theta_ic, plug, ctl, nu2, 1.0, eps, np.sqrt(0.9 * 0.9 / 0.1)),
        )
    return res


if __name__ == "__main__":
    for label, fn in (("binary", binary), ("multi", multi)):
        print("==", label)
        for k, v in fn().items():
            print(k, {kk: (round(vv, 4) if isinstance(vv, float) else {a: round(b, 4) for a, b in vv.items()}) for kk, vv in v.items()})
