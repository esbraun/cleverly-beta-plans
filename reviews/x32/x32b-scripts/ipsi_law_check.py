"""Numeric checks of Kim et al. (2021) on the X32a repeated law (BINARY), per horizon.

1. psi_h(delta) two ways: forward composition under the tilt (censoring off) and the observed-law
   iterated regressions of Theorem 3.1 (pi, omega, m all read off the observed paths).
2. The uncentered EIF of ipsi.py's docstring (Kim Thm 4.1 telescoped): mean equals psi; central
   finite-difference Gateaux derivative of the observed-law functional at sampled paths equals
   phi - psi.
3. Design quantities: EIF SDs, contrasts in SD units, cross-horizon correlations, mechanism-term
   variance share per node, absorbing-reading gap, history-free gap.
"""
import sys, json
sys.path.insert(0, "/home/claude/cleverly-tmle")
import numpy as np, pandas as pd
from tests.studies import ltmle_repeated_law as L

LAW = L.BINARY
PATHS = LAW.paths
T = 3
DELTAS = (0.5, 1.0, 2.0)

def hist(t, history="full"):
    cols = ["W"]
    for s in range(1, t):
        cols.append(f"A{s}")
        if history != "free":
            cols.append(f"Y{s}")
        cols.append(f"L{s+1}")
    return cols

FALLBACK = {"count": 0}

def gmean(frame, w, values, mask, cols, fallback=None):
    """Cell mean; an unseen cell takes the mean over the fit rows (CellMeans's fallback)."""
    v = np.nan_to_num(values)
    out = L.conditional_mean(frame, w, v, mask, cols)
    bad = np.isnan(out)
    if bad.any():
        base = mask if fallback is None else fallback
        out = np.where(bad, np.sum(w * base * v) / np.sum(w * base), out)
    return out

def risk(frame, t):
    m = np.ones(len(frame), bool)
    for s in range(1, t):
        m &= frame[f"C{s}"].to_numpy() == 1.0
    return m

def fit(frame, w, delta, h, *, absorbing=False, history="full", pi_override=None):
    A = {t: frame[f"A{t}"].to_numpy() for t in range(1, T + 1)}
    C = {t: frame[f"C{t}"].to_numpy() for t in range(1, T + 1)}
    pi, om = {}, {}
    for t in range(1, h + 1):
        r = risk(frame, t)
        pi[t] = gmean(frame, w, A[t], r, hist(t, history)) if pi_override is None else pi_override(t)
        om1 = gmean(frame, w, C[t], r & (A[t] == 1), hist(t, history))
        om0 = gmean(frame, w, C[t], r & (A[t] == 0), hist(t, history))
        om[t] = np.where(A[t] == 1, om1, om0)
    y = frame[f"Y{h}"].to_numpy().astype(float)
    if absorbing:
        y = np.max(np.column_stack([frame[f"Y{s}"].to_numpy() for s in range(1, h + 1)]), axis=1)
    target = y
    m, mbar = {}, {}
    for t in range(h, 0, -1):
        obs = risk(frame, t) & (C[t] == 1)
        cols = hist(t, history)
        m1 = gmean(frame, w, target, obs & (A[t] == 1), cols, fallback=obs)
        m0 = gmean(frame, w, target, obs & (A[t] == 0), cols, fallback=obs)
        m[t] = (m0, m1)
        q1 = delta * pi[t] / (delta * pi[t] + 1 - pi[t])
        mbar[t] = q1 * m1 + (1 - q1) * m0
        target = mbar[t]
    psi = float(np.sum(w * mbar[1]))
    return psi, pi, om, m, mbar, y

def eif(frame, w, delta, h, **kw):
    psi, pi, om, m, mbar, y = fit(frame, w, delta, h, **kw)
    A = {t: frame[f"A{t}"].to_numpy() for t in range(1, T + 1)}
    C = {t: frame[f"C{t}"].to_numpy() for t in range(1, T + 1)}
    phi = mbar[1].copy()
    Wprev = np.ones(len(frame))
    mech = {}
    for t in range(1, h + 1):
        r = risk(frame, t)
        Wprev = np.where(r, Wprev, 0.0)
        tilt = (delta * A[t] + 1 - A[t]) / (delta * pi[t] + 1 - pi[t])
        Wt = np.where(r & (C[t] == 1), Wprev * tilt / np.where(r & (C[t] == 1), om[t], 1.0), 0.0)
        Z = mbar[t + 1] if t < h else y
        mt = np.where(A[t] == 1, m[t][1], m[t][0])
        resid = np.where(Wt != 0, np.nan_to_num(Z) - mt, 0.0)
        phi = phi + Wt * resid
        deriv = delta * (m[t][1] - m[t][0]) * (A[t] - pi[t]) / (delta * pi[t] + 1 - pi[t]) ** 2
        mech[t] = np.where(r, Wprev * deriv, 0.0)
        phi = phi + mech[t]
        Wprev = Wt
    return psi, phi, mech

def forward(delta, h):
    f = PATHS[(PATHS.C1 == 1) & (PATHS.C2 == 1) & (PATHS.C3 == 1)].copy()
    f = L.with_latent(f)
    prob = np.full(len(f), 1 / 3)
    from cleverly.datasets.longitudinal import _repeated_outcome
    for t in range(1, T + 1):
        w_ = f.W.to_numpy(); yp = f[f"Y{t-1}"].to_numpy(); yp2 = f[f"Y{t-2}"].to_numpy()
        ap = f[f"A{t-1}"].to_numpy(); lp = f[f"L{t-1}"].to_numpy(); lt = f[f"L{t}"].to_numpy(); at = f[f"A{t}"].to_numpy()
        if t > 1:
            pl = LAW.covariate(w_, ap, yp, lp); prob *= np.where(lt == 1, pl, 1 - pl)
        pa = np.asarray(LAW.treatment(t, w_, lt, yp, ap, yp2), float)
        q = delta * pa / (delta * pa + 1 - pa)
        prob *= np.where(at == 1, q, 1 - q)
        tab = LAW.outcome_table(w_, at, lt, yp, yp2, lp)
        prob *= tab[np.arange(len(f)), f[f"Y{t}"].to_numpy().astype(int)]
    assert abs(prob.sum() - 1) < 1e-12
    return float(np.sum(prob * f[f"Y{h}"].to_numpy()))

def main():
    global w
    w = PATHS["p"].to_numpy()
    out = {"truth": {}, "eif_sd": {}, "mean_check": {}, "mech_share": {}, "absorbing_gap_sd8000": {}, "free_gap_sd2000": {}}
    phis = {}
    for d in DELTAS:
        for h in (1, 2, 3):
            fw = forward(d, h)
            psi, phi, mech = eif(PATHS, w, d, h)
            phis[(d, h)] = phi
            sd = float(np.sqrt(np.sum(w * (phi - psi) ** 2)))
            out["truth"][f"{d}@{h}"] = (fw, psi, fw - psi)
            out["eif_sd"][f"{d}@{h}"] = sd
            out["mean_check"][f"{d}@{h}"] = float(np.sum(w * phi) - psi)
            tot = float(np.sum(w * (phi - psi) ** 2))
            out["mech_share"][f"{d}@{h}"] = [float(np.sum(w * mech[t] ** 2) / tot) for t in mech]
            ab = fit(PATHS, w, d, h, absorbing=True)[0]
            out["absorbing_gap_sd8000"][f"{d}@{h}"] = (ab - psi) / (sd / np.sqrt(8000))
            fr = fit(PATHS, w, d, h, history="free")[0]
            out["free_gap_sd2000"][f"{d}@{h}"] = (fr - psi) / (sd / np.sqrt(2000))
    # contrasts vs delta=1 and 2 vs 0.5
    out["contrast_sd2000"] = {}
    for h in (1, 2, 3):
        for a, b in ((2.0, 1.0), (0.5, 1.0), (2.0, 0.5)):
            diff = phis[(a, h)] - phis[(b, h)]
            val = out["truth"][f"{a}@{h}"][1] - out["truth"][f"{b}@{h}"][1]
            sd = float(np.sqrt(np.sum(w * (diff - val) ** 2)))
            out["contrast_sd2000"][f"{a}v{b}@{h}"] = (val, val / (sd / np.sqrt(2000)), sd)
    # cross-horizon correlation of EIFs, delta=2
    c = {}
    for (h1, h2) in ((1, 2), (1, 3), (2, 3)):
        a = phis[(2.0, h1)] - out["truth"][f"2.0@{h1}"][1]; b = phis[(2.0, h2)] - out["truth"][f"2.0@{h2}"][1]
        c[f"{h1}-{h2}"] = float(np.sum(w * a * b) / np.sqrt(np.sum(w * a * a) * np.sum(w * b * b)))
    out["corr_delta2"] = c
    print(json.dumps(out, indent=1))
    
    # Gateaux: observed-law functional at (1-eps)P + eps*delta_z, central difference
    rng = np.random.default_rng(3)
    idx = rng.choice(len(PATHS), size=40, replace=False, p=w)
    worst = 0.0
    for d, h in ((2.0, 3), (0.5, 2), (2.0, 1)):
        psi = out["truth"][f"{d}@{h}"][1]
        phi = phis[(d, h)]
        for z in idx[:20]:
            eps = 1e-6
            e = np.zeros_like(w); e[z] = 1.0
            up = fit(PATHS, (1 - eps) * w + eps * e, d, h)[0]
            dn = fit(PATHS, (1 + eps) * w - eps * e, d, h)[0]
            g = (up - dn) / (2 * eps)
            worst = max(worst, abs(g - (phi[z] - psi)))
    print("gateaux worst |dPsi - (phi-psi)| over 60 path-directions:", worst)

if __name__ == '__main__':
    main()
