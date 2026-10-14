"""H2 (N8'), M2 (N9, E6 precondition), L8 (E2b): exact-law values on the T = 2 laws.

Laws: tests/discrete_law_repeated.py BINARY and CONTINUOUS (called T2_BINARY and
T2_CONTINUOUS in the plan).  The sample of N = 2 * 4**7 rows realizes each law exactly, so an
in-sample fit with cell-mean nuisances equals the population functional computed here on the
support points with their probabilities.

SDR (Diaz et al. 2023, Eq. 4) at h = 2:  phi_2 = m_2 + r_2 (Y_2 - m_2),
phi_1 = m_1 + r_1 (phi_2 - m_1), estimate P phi_1, curve phi_1 - estimate.
r_t = 1{A_t = d_t} 1{C_t = 1} / (g_t(d_t | H_t) c_t(H_t, d_t)), from the law's tables.
IPSI: the ipsi.py one-step form (Kim Thm 4.1 telescoped), as in x32b-scripts/ipsi_limits.py.

Mutations:
  N8'  the SDR correction is scaled by 0.9 in the transform at every node;
  N9   the censoring factor 1/c_t (SDR) and 1/omega_t (IPSI) is replaced by 1; the indicator
       1{C_t = 1} stays (X32a M5 owns the indicator).
E2b: SDR at the mixed pattern P_mix: node 2 regression on W alone (wrong) with the true
ratio; node 1 regression saturated (correct) with intercept mechanisms (wrong ratio).  The
non-sequential DR estimator with the same nuisances regresses node 1 on m_2, not phi_2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from tests import discrete_law_repeated as D

COLS = ("W", "A1", "C1", "Y1", "L2", "A2", "C2", "Y2")


def support_frame(law: D.RepeatedLaw) -> pd.DataFrame:
    rows = []
    for point in law.support:
        w, a1, c1, y1, l2, a2, c2, y2 = point
        rows.append({
            "W": w, "A1": a1, "C1": c1,
            "Y1": np.nan if y1 is None else law.y1_values[y1],
            "y1lev": -1 if y1 is None else y1,
            "L2": -1 if l2 is None else l2, "A2": -1 if a2 is None else a2,
            "C2": -1 if c2 is None else c2,
            "Y2": np.nan if y2 is None else law.y2_values[y2],
        })
    f = pd.DataFrame(rows)
    f["p"] = law.probs
    f["high"] = [law.high(v) if v >= 0 else 0 for v in f["y1lev"]]
    return f


def cm(f: pd.DataFrame, values: np.ndarray, mask: np.ndarray, key: list[str]) -> np.ndarray:
    """Weighted cell mean of ``values`` among ``mask`` rows, predicted on every row."""
    w = f["p"].to_numpy() * mask
    v = np.nan_to_num(values)
    if not key:
        return np.full(len(f), np.sum(w * v) / np.sum(w))
    g = pd.DataFrame({"k": list(zip(*[f[c] for c in key])), "wv": w * v, "w": w}).groupby("k")[["wv", "w"]].sum()
    means = (g["wv"] / g["w"]).to_dict()
    return np.array([means.get(k, np.nan) for k in zip(*[f[c] for c in key])])


def arms(law, f, plan):
    a1 = np.full(len(f), law.arm1(plan))
    a2 = np.array([law.arm2(plan, w, max(y, 0), max(l, 0)) for w, y, l in zip(f.W, f.y1lev, f.L2)])
    return a1, a2


def true_mech(f):
    w, a1, high, l2, a2 = (f[c].to_numpy() for c in ("W", "A1", "high", "L2", "A2"))
    g1 = D.G1[w]
    c1 = D.C1[w, a1]
    l2c, a2c = np.maximum(l2, 0), np.maximum(a2, 0)
    g2 = D.G2[w, a1, high, l2c]
    c2 = D.C2[w, a1, high, l2c, a2c]
    return g1, c1, g2, c2


def sdr(law, f, plan, h, *, key1, key2, ratio1="true", ratio2="true", omega=True, scale=1.0, nonseq=False):
    """Population SDR (or non-sequential DR) estimate and curve, h in {1, 2}."""
    p = f["p"].to_numpy()
    d1, d2 = arms(law, f, plan)
    A1, C1, A2, C2 = (f[c].to_numpy() for c in ("A1", "C1", "A2", "C2"))
    g1, c1, g2, c2 = true_mech(f)
    # node-1 ratio
    if ratio1 == "true":
        pa1 = np.where(d1 == 1, g1, 1 - g1)
        pc1 = D.C1[f.W.to_numpy(), d1]
    else:  # intercept mechanisms
        mass_a = np.sum(p * (A1 == d1)); pa1 = np.full(len(f), mass_a)
        pc1 = np.full(len(f), np.sum(p * (A1 == d1) * (C1 == 1)) / mass_a)
    if not omega:
        pc1 = np.ones(len(f))
    fol1 = (A1 == d1) & (C1 == 1)
    r1 = np.where(fol1, 1.0 / (pa1 * pc1), 0.0)
    if h == 1:
        y = f["Y1"].to_numpy()
        m1 = cm(f, y, fol1, key1)
        phi1 = m1 + scale * np.where(fol1, r1 * (np.nan_to_num(y) - m1), 0.0)
        est = float(np.sum(p * phi1))
        return est, phi1 - est
    high = f["high"].to_numpy(); l2c = np.maximum(f.L2.to_numpy(), 0)
    pa2 = np.where(d2 == 1, g2, 1 - g2) if ratio2 == "true" else None
    pc2 = D.C2[f.W.to_numpy(), A1, high, l2c, d2] if omega else np.ones(len(f))
    fol2 = fol1 & (A2 == d2) & (C2 == 1)
    r2 = np.where(fol2, 1.0 / (pa2 * pc2), 0.0)
    y = f["Y2"].to_numpy()
    m2 = cm(f, y, fol2, key2)
    phi2 = m2 + scale * np.where(fol2, r2 * (np.nan_to_num(y) - m2), 0.0)
    target = m2 if nonseq else phi2
    m1 = cm(f, np.where(fol1, target, 0.0), fol1, key1)
    if nonseq:
        phi1 = m1 + np.where(fol1, r1 * (m2 - m1), 0.0) + np.where(fol2, r1 * r2 * (np.nan_to_num(y) - m2), 0.0)
    else:
        phi1 = m1 + scale * np.where(fol1, r1 * (phi2 - m1), 0.0)
    est = float(np.sum(p * phi1))
    return est, phi1 - est


def ipsi(law, f, delta, h, *, mkey, omega=True):
    """Population IPSI one-step estimate and curve, saturated true mechanisms."""
    p = f["p"].to_numpy()
    A = {1: f.A1.to_numpy(), 2: f.A2.to_numpy()}
    C = {1: f.C1.to_numpy(), 2: f.C2.to_numpy()}
    g1, c1, g2, c2 = true_mech(f)
    pi = {1: g1, 2: g2}
    om = {1: c1, 2: c2} if omega else {1: np.ones(len(f)), 2: np.ones(len(f))}
    risk = {1: np.ones(len(f), bool), 2: C[1] == 1}
    hist = {1: ["W"], 2: ["W", "A1", "Y1", "L2"]}
    keys = {t: (hist[t] if mkey == "full" else ["W"]) for t in (1, 2)}
    y = f[f"Y{h}"].to_numpy()
    target = y; m = {}; mbar = {}
    for t in range(h, 0, -1):
        obs = risk[t] & (C[t] == 1)
        m1 = cm(f, target, obs & (A[t] == 1), keys[t]); m0 = cm(f, target, obs & (A[t] == 0), keys[t])
        q1 = delta * pi[t] / (delta * pi[t] + 1 - pi[t])
        m[t] = (m0, m1); mbar[t] = q1 * m1 + (1 - q1) * m0; target = mbar[t]
    phi = mbar[1].copy(); wprev = np.ones(len(f))
    for t in range(1, h + 1):
        r = risk[t]; wprev = np.where(r, wprev, 0.0)
        tilt = (delta * A[t] + 1 - A[t]) / (delta * pi[t] + 1 - pi[t])
        keep = r & (C[t] == 1)
        wt = np.where(keep, wprev * tilt / np.where(keep, om[t], 1.0), 0.0)
        z = mbar[t + 1] if t < h else y
        mt = np.where(A[t] == 1, m[t][1], m[t][0])
        phi = phi + np.where(wt != 0, wt * (np.nan_to_num(z) - np.nan_to_num(mt)), 0.0)
        phi = phi + np.where(r, wprev * delta * (np.nan_to_num(m[t][1]) - np.nan_to_num(m[t][0])) * (A[t] - pi[t]) / (delta * pi[t] + 1 - pi[t]) ** 2, 0.0)
        wprev = wt
    est = float(np.sum(p * phi))
    return est, phi - est


def tilt_truth(law, delta, h):
    """Forward composition of the tilt with censoring off (independent of ipsi())."""
    total = 0.0
    for w in (0, 1):
        q1 = delta * D.G1[w] / (delta * D.G1[w] + 1 - D.G1[w])
        for a1, pa in ((1, q1), (0, 1 - q1)):
            for y1, py in enumerate(law.y1_table(w, a1)):
                if h == 1:
                    total += D.P_W[w] * pa * py * law.y1_values[y1]; continue
                hi = law.high(y1)
                for l2 in (0, 1):
                    pl = D.P_L2[w, a1, hi] if l2 == 1 else 1 - D.P_L2[w, a1, hi]
                    g = D.G2[w, a1, hi, l2]; q2 = delta * g / (delta * g + 1 - g)
                    for a2, pa2 in ((1, q2), (0, 1 - q2)):
                        mean = sum(v * q for v, q in zip(law.y2_values, law.y2_table(w, a1, y1, l2, a2)))
                        total += D.P_W[w] * pa * py * pl * pa2 * mean
    return total


FULL2 = ["W", "y1lev", "L2"]
for law, name in ((D.BINARY, "T2_BINARY"), (D.CONTINUOUS, "T2_CONTINUOUS")):
    f = support_frame(law)
    print(f"===== {name}")
    for plan in law.regimens:
        for h in (1, 2):
            truth = law.truth[f"ey_regimen[{plan} @ t={h}]"]
            sat, sat_curve = sdr(law, f, plan, h, key1=["W"], key2=FULL2)
            e2, e2_curve = sdr(law, f, plan, h, key1=["W"], key2=["W"])
            # W-only plug-in through the chain (no correction): node-1 regression of m2
            pl, _ = sdr(law, f, plan, h, key1=["W"], key2=["W"], scale=0.0)
            n8, n8_curve = sdr(law, f, plan, h, key1=["W"], key2=["W"], scale=0.9)
            n9, n9_curve = sdr(law, f, plan, h, key1=["W"], key2=["W"], omega=False)
            _, e1_n9_curve = sdr(law, f, plan, h, key1=["W"], key2=FULL2, omega=False)
            line = (f"SDR {plan}@{h}: truth {truth:.6f}; E1 sat {sat - truth:+.1e}; E2 W-only {e2 - truth:+.1e}; "
                    f"W-only plug-in gap {pl - truth:+.6f}; N8' E2 move {n8 - e2:+.6f}, E3 max|dcurve| {np.max(np.abs(n8_curve - e2_curve)):.4f}; "
                    f"N9 E2 move {n9 - e2:+.6f}, E3 max|dcurve| {np.max(np.abs(n9_curve - e2_curve)):.4f}, E1 max|dcurve| {np.max(np.abs(e1_n9_curve - sat_curve)):.4f}")
            if h == 2:
                mix, _ = sdr(law, f, plan, 2, key1=["W"], key2=["W"], ratio1="intercept")
                ns, _ = sdr(law, f, plan, 2, key1=["W"], key2=["W"], ratio1="intercept", nonseq=True)
                line += f"; E2b SDR at P_mix {mix - truth:+.1e}, non-sequential DR at P_mix {ns - truth:+.6f}"
            print(line)
    for delta in (0.5, 2.0):
        for h in (1, 2):
            truth = tilt_truth(law, delta, h)
            e5, e5_curve = ipsi(law, f, delta, h, mkey="full")
            e6, e6_curve = ipsi(law, f, delta, h, mkey="W")
            n9_6, n9_6c = ipsi(law, f, delta, h, mkey="W", omega=False)
            n9_5, n9_5c = ipsi(law, f, delta, h, mkey="full", omega=False)
            print(f"IPSI delta={delta}@{h}: truth {truth:.6f}; E5 sat {e5 - truth:+.1e}; E6 W-only {e6 - truth:+.1e}; "
                  f"N9 (omega:=1) E6 gap {n9_6 - truth:+.6f}, E5 estimate move {n9_5 - e5:+.1e}, E5 max|dcurve| {np.max(np.abs(n9_5c - e5_curve)):.4f}, E6 max|dcurve| {np.max(np.abs(n9_6c - e6_curve)):.4f}")
