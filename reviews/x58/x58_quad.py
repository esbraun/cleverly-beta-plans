"""X58 law-level quadrature: population fits and the exact stacked asymptotic variance.

Each Gauss-Hermite node of W = (W1, W2, W3) is expanded into the four (A, Y) cells with
probability g0(A | W) Qbar0(A, W)^Y (1 - Qbar0)^(1 - Y).  Population M-estimation is then a
weighted fit on that grid, and A = E dU/dtheta, B = E U U' are weighted averages.
"""

from __future__ import annotations

import sys

import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from scipy.special import expit, logit

sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests.studies import oat_per_arm_laws as laws  # noqa: E402

LAW = laws.BINARY_ACTIVE
CLIP = laws.LOGIT_CLIP
ALPHA = 0.9995


def law_g0(W):
    return LAW.mechanism(W[:, 0], W[:, 2])[:, 1]


def law_q(a, W):
    return LAW.outcome_probability(a, W[:, 0], W[:, 1])


def grid(nodes=30, g0f=None, qf=None):
    g0f = g0f or law_g0
    qf = qf or law_q
    x, w = hermegauss(nodes)
    w = w / w.sum()
    w1, w2, w3 = np.meshgrid(x, x, x, indexing="ij")
    mass = (w[:, None, None] * w[None, :, None] * w[None, None, :]).ravel()
    W = np.column_stack([w1.ravel(), w2.ravel(), w3.ravel()])
    g1 = g0f(W)
    g0 = np.column_stack([1 - g1, g1])
    rows = []
    for a in (0, 1):
        qa = qf(a, W)
        for y in (0, 1):
            p = g0[:, a] * (qa if y else 1 - qa)
            rows.append((W, np.full(len(W), float(a)), np.full(len(W), float(y)), mass * p))
    W = np.concatenate([r[0] for r in rows])
    A = np.concatenate([r[1] for r in rows])
    Y = np.concatenate([r[2] for r in rows])
    om = np.concatenate([r[3] for r in rows])
    return W, A, Y, om / om.sum()


def newton(x, y, om, tol=1e-13):
    b = np.zeros(x.shape[1])
    for _ in range(200):
        m = expit(x @ b)
        step = np.linalg.solve((x * (om * m * (1 - m))[:, None]).T @ x, x.T @ (om * (y - m)))
        b += step
        if np.max(np.abs(step)) < tol:
            break
    return b


def basis(q, degree, kind="logit"):
    if kind == "logit":
        qc = np.clip(q, CLIP, 1 - CLIP)
        z = logit(qc)
        inside = ((q > CLIP) & (q < 1 - CLIP)).astype(float)
        dz = inside  # d z / d l
    else:  # raw probability scale: z = q, dz/dl = q(1-q)
        z = q
        dz = q * (1 - q)
    phi = np.column_stack([np.ones_like(z)] + [z**k for k in range(1, degree + 1)])
    dphi = np.column_stack([np.zeros_like(z)] + [k * z ** (k - 1) for k in range(1, degree + 1)])
    return phi, dphi * dz[:, None]


def design(a, w):
    a = np.asarray(a, float).reshape(-1, 1)
    return np.column_stack([np.ones(len(w)), a, w, a * w])


def population(W, A, Y, om, degree=3, kind="logit", bounds=laws.G_BOUNDS, cols=None,
               fixed_beta=None):
    Wo = W if cols is None else W[:, cols]
    X = design(A, Wo)
    beta = newton(X, Y, om) if fixed_beta is None else fixed_beta
    fit = {"beta": beta, "X": X, "Y": Y, "om": om, "arms": {}, "W": W, "A": A}
    lo, hi = bounds
    for a in (0.0, 1.0):
        Xa = design(np.full(len(Y), a), Wo)
        q = expit(Xa @ beta)
        phi, dphi = basis(q, degree, kind)
        R = (A == a).astype(float)
        gamma = newton(phi, R, om)
        G = expit(phi @ gamma)
        Gt = np.clip(G, lo, hi)
        m = ((G > lo) & (G < hi)).astype(float)
        H = 1 / Gt
        mq = ((q > 1 - ALPHA) & (q < ALPHA)).astype(float)
        lq = logit(np.clip(q, 1 - ALPHA, ALPHA))
        eps = 0.0
        for _ in range(200):
            qs = expit(lq + eps * H)
            step = np.sum(om * R * H * (Y - qs)) / np.sum(om * R * H**2 * qs * (1 - qs))
            eps += step
            if abs(step) < 1e-15:
                break
        qs = expit(lq + eps * H)
        fit["arms"][a] = dict(Xa=Xa, q=q, phi=phi, dphi=dphi, R=R, gamma=gamma, G=G, Gt=Gt,
                              m=m, H=H, mq=mq, eps=eps, qs=qs, psi=float(np.sum(om * qs)),
                              clipped=float(np.sum(om * (1 - m)) ))
    return fit


def jacobian(fit, zero=(), estimate_beta=True):
    om = fit["om"]
    X, Y = fit["X"], fit["Y"]
    p = X.shape[1]
    qobs = expit(X @ fit["beta"])
    U = [X * (Y - qobs)[:, None]] if estimate_beta else []
    sizes = [p] if estimate_beta else []
    arms = (0.0, 1.0)
    for a in arms:
        d = fit["arms"][a]
        U += [d["phi"] * (d["R"] - d["G"])[:, None], (d["R"] * d["H"] * (Y - d["qs"]))[:, None]]
        sizes += [d["phi"].shape[1], 1]
    for a in arms:
        d = fit["arms"][a]
        U.append((d["qs"] - d["psi"])[:, None])
        sizes.append(1)
    U = np.column_stack(U)
    k = U.shape[1]
    J = np.zeros((k, k))
    off = np.cumsum([0] + sizes)
    b0 = 1 if estimate_beta else 0
    ib = slice(0, p)
    if estimate_beta:
        J[ib, ib] = -(X * (om * qobs * (1 - qobs))[:, None]).T @ X
    for j, a in enumerate(arms):
        d = fit["arms"][a]
        ig = slice(off[b0 + 2 * j], off[b0 + 1 + 2 * j])
        ie = off[b0 + 1 + 2 * j]
        ip = off[b0 + 2 * len(arms) + j]
        q, phi, dphi, R, G, Gt, m, H, eps, qs, Xa, mq = (
            d[x] for x in ("q", "phi", "dphi", "R", "G", "Gt", "m", "H", "eps", "qs", "Xa", "mq"))
        v = qs * (1 - qs)
        dG_dg = (G * (1 - G))[:, None] * phi
        dH_dg = -(m / Gt**2)[:, None] * dG_dg
        J[ig, ig] = -(phi * (om * G * (1 - G))[:, None]).T @ phi
        dqs_dg = (v * eps)[:, None] * dH_dg
        dqs_de = v * H
        J[ie, ie] = -np.sum(om * R * H * dqs_de)
        J[ie, ig] = np.sum(om[:, None] * ((R * (Y - qs))[:, None] * dH_dg - (R * H)[:, None] * dqs_dg), 0)
        J[ip, ip] = -1.0
        J[ip, ie] = np.sum(om * dqs_de)
        J[ip, ig] = np.sum(om[:, None] * dqs_dg, 0)
        if estimate_beta:
            dphi_db = dphi[:, :, None] * Xa[:, None, :]
            lin_l = dphi @ d["gamma"]
            dG_db = (G * (1 - G) * lin_l)[:, None] * Xa
            dH_db = -(m / Gt**2)[:, None] * dG_db
            dqs_db = v[:, None] * (Xa * mq[:, None] + eps * dH_db)
            J[ig, ib] = np.einsum("nrp,n->rp", dphi_db, om * (R - G)) - phi.T @ (om[:, None] * dG_db)
            J[ie, ib] = np.sum(om[:, None] * ((R * (Y - qs))[:, None] * dH_db - (R * H)[:, None] * dqs_db), 0)
            J[ip, ib] = np.sum(om[:, None] * dqs_db, 0)
            if "beta" in zero:
                J[ig, ib] = 0; J[ie, ib] = 0; J[ip, ib] = 0
            if "beta_via_G" in zero:  # keep only the direct q path in psi and eps
                J[ig, ib] = 0
                dqs_db0 = v[:, None] * (Xa * mq[:, None])
                J[ie, ib] = -np.sum(om[:, None] * (R * H)[:, None] * dqs_db0, 0)
                J[ip, ib] = np.sum(om[:, None] * dqs_db0, 0)
        if "gamma" in zero:
            J[ie, ig] = 0; J[ip, ig] = 0
        if "kappa" in zero:  # force the eps coefficient to the efficient one (kappa = 1)
            J[ip, ie] = -J[ie, ie]
    return J, U


def avar(fit, **kw):
    J, U = jacobian(fit, **kw)
    om = fit["om"]
    B = (U * om[:, None]).T @ U
    Ji = np.linalg.inv(J)
    V = Ji @ B @ Ji.T
    v0, v1, c01 = V[-2, -2], V[-1, -1], V[-2, -1]
    return dict(ey0=v0, ey1=v1, cov=c01, ate=v0 + v1 - 2 * c01)


def plugin_avar(fit):
    om = fit["om"]
    curves = []
    for a in (0.0, 1.0):
        d = fit["arms"][a]
        curves.append(d["R"] * d["H"] * (fit["Y"] - d["qs"]) + d["qs"] - d["psi"])
    c = curves[1] - curves[0]
    return float(np.sum(om * c**2))


def report(tag, g0f=None, qf=None, **kw):
    W, A, Y, om = grid(kw.pop("nodes", 30), g0f, qf)
    fit = population(W, A, Y, om, **kw)
    full = avar(fit)
    truth = {f"ey{a}": float(np.sum(om * (qf or law_q)(a, W))) for a in (0, 1)}
    out = [f"{tag}: psi*=({fit['arms'][0.0]['psi']:.5f},{fit['arms'][1.0]['psi']:.5f}) "
           f"psi0=({truth['ey0']:.5f},{truth['ey1']:.5f}) eps*=({fit['arms'][0.0]['eps']:.2e},"
           f"{fit['arms'][1.0]['eps']:.2e}) clipped=({fit['arms'][0.0]['clipped']:.3f},"
           f"{fit['arms'][1.0]['clipped']:.3f})"]
    sd = {k: np.sqrt(v) for k, v in full.items() if k != "cov"}
    out.append(f"  sqrt(n) sd: ey0 {sd['ey0']:.4f} ey1 {sd['ey1']:.4f} ate {sd['ate']:.4f} "
               f"corr {full['cov']/np.sqrt(full['ey0']*full['ey1']):.3f}")
    out.append(f"  plugin ate sd {np.sqrt(plugin_avar(fit)):.4f}")
    for z in ("beta", "gamma", "kappa", "beta_via_G"):
        v = avar(fit, zero=(z,))
        out.append(f"  zero {z:<10}: ate sd {np.sqrt(v['ate']):.4f}  ratio to full {np.sqrt(v['ate']/full['ate']):.4f}")
    # kappa
    for a in (0.0, 1.0):
        d = fit["arms"][a]
        v = d["qs"] * (1 - d["qs"])
        kap = np.sum(om * v * d["H"]) / np.sum(om * d["R"] * v * d["H"] ** 2)
        out.append(f"  kappa[{a}] = {kap:.4f}")
    print("\n".join(out), flush=True)


if __name__ == "__main__":
    report("W-a: binary_active, Q drops W1 (confounder)", cols=[1, 2])
    # kappa law: treatment U-shaped in W1, outcome reads W1
    gU = lambda W: expit(-1.2 + 1.2 * W[:, 0] ** 2 + 0.5 * W[:, 2])
    qU = lambda a, W: expit(-0.2 + 0.4 * a + (0.9 + 0.3 * a) * W[:, 0] + 0.4 * W[:, 1])
    report("W-b: U-shaped g, linear-logit G", gU, qU, degree=1)
    report("W-b: U-shaped g, cubic-logit G", gU, qU, degree=3)
    report("W-b: U-shaped g, linear raw-q G", gU, qU, degree=1, kind="raw")
    # bounds law
    gB = lambda W: expit(2.5 * W[:, 0] + 0.8 * W[:, 2])
    qB = lambda a, W: expit(-0.2 + 0.5 * a + 1.5 * W[:, 0] + 0.5 * W[:, 1])
    report("W-c: steep g, bounds (0.01,0.99)", gB, qB, bounds=(0.01, 0.99))
    report("W-c: steep g, bounds (0.05,0.95)", gB, qB, bounds=(0.05, 0.95))
    report("W-c: steep g, bounds (0.1,0.9)", gB, qB, bounds=(0.1, 0.9))
    # asymmetric arms
    gD = lambda W: expit(0.5 * W[:, 0] + 1.6 * W[:, 2])
    qD = lambda a, W: expit(np.where(a == 1, 0.5 + 0.4 * W[:, 0] + 0.9 * W[:, 1], -0.3 + 0.8 * W[:, 0] + 0.3 * W[:, 1]))
    report("W-d: asymmetric arms", gD, qD)
    report("W-d: asymmetric arms, Q drops W1", gD, qD, cols=[1, 2])
