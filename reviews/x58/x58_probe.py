"""X58 design probe: the stacked-equation curve of the per-arm OAT fit, in sample.

Refits every stage by hand (outcome GLM, per-arm cubic-logit mechanism, g_bounds, the
logistic fluctuation, the average), checks the point estimate against CTMLE, and builds the
stacked sandwich curve with an analytic Jacobian.  Compares with the oracle c' IF_beta
diagnostic and with the Monte Carlo spread.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
from scipy.special import expit, logit

sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests.studies import oat_per_arm_laws as laws  # noqa: E402
from tests.diagnostics.x17_generated_design.run import per_arm  # noqa: E402

LAW = laws.BINARY_ACTIVE
LO, HI = laws.G_BOUNDS
ALPHA = 0.9995
CLIP = laws.LOGIT_CLIP


def newton_logit(x, y, w=None, tol=1e-12, iters=100):
    n, p = x.shape
    b = np.zeros(p)
    for _ in range(iters):
        m = expit(x @ b)
        g = x.T @ (y - m)
        h = (x * (m * (1 - m))[:, None]).T @ x
        step = np.linalg.solve(h, g)
        b = b + step
        if np.max(np.abs(step)) < tol:
            break
    return b


def basis(q, degree=3):
    qc = np.clip(q, CLIP, 1 - CLIP)
    l = logit(qc)
    inside = (q > CLIP) & (q < 1 - CLIP)
    phi = np.column_stack([np.ones_like(l)] + [l**k for k in range(1, degree + 1)])
    # d phi / d l, zero where the clip binds
    dphi = np.column_stack([np.zeros_like(l)] + [k * l ** (k - 1) for k in range(1, degree + 1)])
    return phi, dphi * inside[:, None], l


def design(a, w):
    a = np.asarray(a, float).reshape(-1, 1)
    return np.column_stack([np.ones(len(w)), a, w, a * w])


def fit_all(frame, degree=3, lo=LO, hi=HI, outcome_cols=None):
    w = frame[["W1", "W2", "W3"]].to_numpy()
    if outcome_cols is not None:
        w_out = w[:, outcome_cols]
    else:
        w_out = w
    A = frame["A"].to_numpy()
    Y = frame["Y"].to_numpy()
    n = len(Y)
    X = design(A, w_out)
    beta = newton_logit(X, Y)
    out = {"beta": beta, "X": X, "A": A, "Y": Y, "n": n, "arms": {}}
    for a in (0.0, 1.0):
        Xa = design(np.full(n, a), w_out)
        q = expit(Xa @ beta)
        phi, dphi, l = basis(q, degree)
        R = (A == a).astype(float)
        gamma = newton_logit(phi, R)
        G = expit(phi @ gamma)
        Gt = np.clip(G, lo, hi)
        m = ((G > lo) & (G < hi)).astype(float)
        H = 1.0 / Gt
        qc = np.clip(q, 1 - ALPHA, ALPHA)
        mq = ((q > 1 - ALPHA) & (q < ALPHA)).astype(float)
        lq = logit(qc)
        # solve the 1-d logistic fluctuation on arm-a rows
        eps = 0.0
        for _ in range(200):
            qs = expit(lq + eps * H)
            score = np.sum(R * H * (Y - qs))
            info = np.sum(R * H**2 * qs * (1 - qs))
            step = score / info
            eps += step
            if abs(step) < 1e-14:
                break
        qs = expit(lq + eps * H)
        out["arms"][a] = dict(Xa=Xa, q=q, phi=phi, dphi=dphi, R=R, gamma=gamma, G=G, Gt=Gt,
                              m=m, H=H, mq=mq, eps=eps, qs=qs, psi=qs.mean())
    return out


def stacked_curves(fit, kappa_one=False, drop=()):
    """Row-wise influence curves of (psi_0, psi_1) from the stacked sandwich."""
    n = fit["n"]
    X, Y = fit["X"], fit["Y"]
    p = X.shape[1]
    qobs = expit(X @ fit["beta"])
    U = [X * (Y - qobs)[:, None]]
    sizes = [p]
    blocks = {}
    # parameter order: beta, then per arm (gamma, eps), then psi_0, psi_1
    arms = (0.0, 1.0)
    for a in arms:
        d = fit["arms"][a]
        U.append(d["phi"] * (d["R"] - d["G"])[:, None])
        U.append((d["R"] * d["H"] * (Y - d["qs"]))[:, None])
        sizes += [d["phi"].shape[1], 1]
    for a in arms:
        d = fit["arms"][a]
        U.append((d["qs"] - d["psi"])[:, None])
        sizes.append(1)
    U = np.column_stack(U)
    k = U.shape[1]
    J = np.zeros((k, k))
    off = np.cumsum([0] + sizes)
    ib = slice(0, p)
    J[ib, ib] = -(X * (qobs * (1 - qobs))[:, None]).T @ X / n
    for j, a in enumerate(arms):
        d = fit["arms"][a]
        ig = slice(off[1 + 2 * j], off[2 + 2 * j])
        ie = off[2 + 2 * j]
        ip = off[1 + 2 * len(arms) + j]
        q, phi, dphi, R, G, Gt, m, H, eps, qs, Xa, mq = (
            d[x] for x in ("q", "phi", "dphi", "R", "G", "Gt", "m", "H", "eps", "qs", "Xa", "mq")
        )
        dq_db = Xa * (q * (1 - q))[:, None]  # dq/dbeta
        dl_db = Xa * mq[:, None]  # d logit(clip q) / dbeta
        # d phi / d beta = dphi/dl * dl/dbeta, with l = logit(q) (unclipped q inside CLIP)
        dphi_db = dphi[:, :, None] * Xa[:, None, :]  # n x r x p
        lin_l = dphi @ d["gamma"]  # d(phi'gamma)/dl
        dG_db = (G * (1 - G) * lin_l)[:, None] * Xa
        dG_dg = (G * (1 - G))[:, None] * phi
        # gamma equations
        J[ig, ig] = -(phi * (G * (1 - G))[:, None]).T @ phi / n
        J[ig, ib] = (np.einsum("nrp,n->rp", dphi_db, R - G) - phi.T @ dG_db) / n
        dH_dg = -(m / Gt**2)[:, None] * dG_dg
        dH_db = -(m / Gt**2)[:, None] * dG_db
        v = qs * (1 - qs)
        dqs_db = v[:, None] * (dl_db + eps * dH_db)
        dqs_dg = (v * eps)[:, None] * dH_dg
        dqs_de = v * H
        # eps equation
        J[ie, ie] = -np.mean(R * H * dqs_de)
        J[ie, ig] = np.mean((R * (Y - qs))[:, None] * dH_dg - (R * H)[:, None] * dqs_dg, axis=0)
        J[ie, ib] = np.mean((R * (Y - qs))[:, None] * dH_db - (R * H)[:, None] * dqs_db, axis=0)
        # psi equation
        J[ip, ip] = -1.0
        J[ip, ie] = np.mean(dqs_de)
        J[ip, ig] = np.mean(dqs_dg, axis=0)
        J[ip, ib] = np.mean(dqs_db, axis=0)
        for name in drop:
            if name == "beta":
                J[ie, ib] = 0
                J[ip, ib] = 0
                J[ig, ib] = 0
            if name == "gamma":
                J[ie, ig] = 0
                J[ip, ig] = 0
    IF = -np.linalg.solve(J, U.T).T
    return IF[:, -2:], J, U


def oracle_curve(fit, frame, cleverly_ate_curve=None):
    n = fit["n"]
    X, Y = fit["X"], fit["Y"]
    qobs = expit(X @ fit["beta"])
    info = (X * (qobs * (1 - qobs))[:, None]).T @ X / n
    if_beta = np.linalg.solve(info, (X * (Y - qobs)[:, None]).T).T
    g0 = LAW.mechanism(frame["W1"].to_numpy(), frame["W3"].to_numpy())
    curves = []
    for j, a in enumerate((0.0, 1.0)):
        d = fit["arms"][a]
        plug = d["R"] * d["H"] * (Y - d["qs"]) + d["qs"] - d["psi"]
        grad = d["Xa"] * (d["q"] * (1 - d["q"]))[:, None]
        c = np.mean(grad * (1 - g0[:, j] / d["Gt"])[:, None], axis=0)
        curves.append((plug, plug + if_beta @ c))
    return curves


def main(n=1500, reps=200, degree=3, check=True, outcome_cols=None):
    truth = LAW.truth()
    rows = []
    for r in range(reps):
        frame, _ = LAW.sample(n, 900_000 + r)
        fit = fit_all(frame, degree, outcome_cols=outcome_cols)
        if check and r < 1 and degree == 3 and outcome_cols is None:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res = per_arm(frame, laws.interaction_outcome(2))
            print("psi check", res["ey1"].psi - fit["arms"][1.0]["psi"],
                  res["ey0"].psi - fit["arms"][0.0]["psi"],
                  "plugin se", res["ate"].plugin_std_error)
        curves, J, U = stacked_curves(fit)
        ate_if = curves[:, 1] - curves[:, 0]
        plug = [fit["arms"][a]["R"] * fit["arms"][a]["H"] * (fit["Y"] - fit["arms"][a]["qs"])
                + fit["arms"][a]["qs"] - fit["arms"][a]["psi"] for a in (0.0, 1.0)]
        orc = oracle_curve(fit, frame)
        se = lambda c: float(np.sqrt(np.var(c, ddof=1) / n))
        rows.append((fit["arms"][1.0]["psi"] - fit["arms"][0.0]["psi"],
                     fit["arms"][0.0]["psi"], fit["arms"][1.0]["psi"],
                     se(ate_if), se(plug[1] - plug[0]), se(orc[1][1] - orc[0][1]),
                     se(curves[:, 0]), se(curves[:, 1]),
                     float(np.cov(curves[:, 0], curves[:, 1])[0, 1] / n)))
    a = np.array(rows)
    sd = a[:, :3].std(axis=0, ddof=1)
    print(f"n={n} reps={reps} degree={degree} outcome_cols={outcome_cols}")
    print(" ate sd", sd[0], "stacked se", a[:, 3].mean(), "ratio", a[:, 3].mean() / sd[0])
    print(" plugin ratio", a[:, 4].mean() / sd[0], "oracle-c ratio", a[:, 5].mean() / sd[0])
    print(" ey0 ratio", a[:, 6].mean() / sd[1], "ey1 ratio", a[:, 7].mean() / sd[2])
    emp_cov = np.cov(a[:, 1], a[:, 2])[0, 1]
    print(" cov(ey0,ey1) emp", emp_cov, "reported", a[:, 8].mean())
    cover = np.mean(np.abs(a[:, 0] - truth["ate"]) <= 1.959964 * a[:, 3])
    print(" ate cover vs psi0", cover, "bias", a[:, 0].mean() - truth["ate"])


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=1500)
    p.add_argument("--reps", type=int, default=200)
    p.add_argument("--degree", type=int, default=3)
    p.add_argument("--drop-w2", action="store_true")
    args = p.parse_args()
    main(args.n, args.reps, args.degree, outcome_cols=[0, 2] if args.drop_w2 else None)
