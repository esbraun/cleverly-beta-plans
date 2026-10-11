"""X4 planning probe: longhand SDR and ICE-TMLE on the exact two-node law.

Read-only use of the x4 worktree's law module.  Static regimens only.  Patterns name, per
node, which nuisance is wrong: "m" = main-terms outcome regression (wrong), "r" = constant
mechanism (wrong), "" = both right, "mr" = both wrong.
"""

import sys

import numpy as np
from scipy.special import expit, logit
from sklearn.linear_model import LinearRegression, LogisticRegression

sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x4")
from tests import discrete_law_longitudinal as law  # noqa: E402

f = law.frame()
W, A1, C1, L2, A2, C2, Y = (f[c].to_numpy() for c in ("W", "A1", "C1", "L2", "A2", "C2", "Y"))
n = len(f)
w_i = W.astype(int)
a1_i = A1.astype(int)
l2_i = np.nan_to_num(L2).astype(int)
a2_i = np.nan_to_num(A2).astype(int)


def mech(true):
    g1 = law.G1[w_i]
    c1 = law.C1[w_i, a1_i]
    g2 = law.G2[w_i, a1_i, l2_i]
    c2 = law.C2[w_i, a1_i, l2_i, a2_i]
    if not true:
        return g1, c1, g2, c2
    return g1, c1, g2, c2


def cell_mean(x, y, fit_rows):
    keys = [tuple(r) for r in x]
    out = np.zeros(n)
    table = {}
    for k in set(keys[i] for i in np.flatnonzero(fit_rows)):
        rows = fit_rows & np.array([kk == k for kk in keys])
        table[k] = y[rows].mean()
    for i, k in enumerate(keys):
        out[i] = table.get(k, 0.5)
    return out


def run(a1, a2, wrong1, wrong2):
    g1 = law.G1[w_i]
    c1 = law.C1[w_i, a1_i]
    g2 = law.G2[w_i, a1_i, l2_i]
    c2 = law.C2[w_i, a1_i, l2_i, a2_i]
    p1 = np.where(A1 == a1, g1 if a1 == 1 else 1 - g1, 0.0) * c1  # true g c at assigned arm
    p2 = (g2 if a2 == 1 else 1 - g2) * c2
    follow1 = (A1 == a1) & (C1 == 1)
    follow2 = follow1 & (np.nan_to_num(A2, nan=-1) == a2) & (np.nan_to_num(C2) == 1)
    at2 = follow1
    if "r" in wrong1:
        p1 = np.full(n, (follow1.mean()))  # constant: marginal follow probability
    if "r" in wrong2:
        p2 = np.full(n, follow2.sum() / follow1.sum())
    r1 = np.where(follow1, 1 / p1, 0.0)
    r2 = np.where(follow2, 1 / np.where(at2, p2, 1.0), 0.0)
    x2 = np.column_stack([W, l2_i])
    x1 = W[:, None]
    yv = np.nan_to_num(Y)

    def fit2(target, rows):
        if "m" in wrong2:
            model = LogisticRegression(penalty=None).fit(x2[rows], (target[rows] > 0.5).astype(int)) if False else None
            lr = LinearRegression().fit(x2[rows][:, 1:], target[rows])
            return np.clip(lr.predict(x2), 0, 1) if False else lr.predict(x2[:, 1:])
        return cell_mean(x2, target, rows)

    def fit1(target, rows):
        if "m" in wrong1:
            return np.full(n, target[rows].mean())  # intercept only: wrong
        return cell_mean(x1, target, rows)

    # ----- SDR
    m2 = fit2(yv, follow2)
    phi2 = np.where(at2, m2 + r2 * (yv - m2), 0.0)
    m1 = fit1(phi2, follow1)
    phi1 = m1 + r1 * (phi2 - m1)
    sdr = phi1.mean()
    # ----- ICE-TMLE (loss-weighted intercept fluctuation, cumulative weights)
    q2 = np.clip(m2, 1e-6, 1 - 1e-6)
    wt2 = r1 * np.where(at2, 1 / np.where(at2, p2, 1.0), 0.0)
    eps2 = _solve(yv, q2, wt2, follow2)
    q2s = expit(logit(q2) + eps2)
    q1 = np.clip(fit1(q2s, follow1), 1e-6, 1 - 1e-6)
    eps1 = _solve(q2s, q1, r1, follow1)
    q1s = expit(logit(q1) + eps1)
    tmle = q1s.mean()
    return sdr, tmle


def _solve(y, q, w, rows):
    eps = 0.0
    for _ in range(100):
        p = expit(logit(q) + eps)
        score = np.sum((w * (y - p))[rows])
        info = np.sum((w * p * (1 - p))[rows])
        step = score / info
        eps += step
        if abs(step) < 1e-14:
            break
    return eps


truth = {lab: law.TRUTH[f"ey_regimen[{lab}]"] for lab in ("always", "never")}
for lab, (a1, a2) in {"always": (1, 1), "never": (0, 0)}.items():
    for name, (wr1, wr2) in {
        "both_correct": ("", ""),
        "P_A m-right/r-wrong both": ("r", "r"),
        "P_B node1 m-wrong, node2 r-wrong": ("m", "r"),
        "P_C m-wrong both (r right)": ("m", "m"),
        "P_D node1 r-wrong, node2 m-wrong": ("r", "m"),
        "ctrl node2 both wrong": ("", "mr"),
    }.items():
        sdr, tmle = run(a1, a2, wr1, wr2)
        print(f"{lab:7s} {name:35s} SDR err {sdr - truth[lab]: .3e}  TMLE err {tmle - truth[lab]: .3e}")

eif = law.eif("ate_regimen[always vs never]")
sd = float(np.sqrt(np.sum(law.PROBS * eif**2)))
print("truth always", truth["always"], "never", truth["never"], "ate", truth["always"] - truth["never"], "eif sd", sd)
