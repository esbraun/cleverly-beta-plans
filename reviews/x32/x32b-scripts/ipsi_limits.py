"""Exact population limits of IPSI controls on the X32a law, per horizon (h = 3 mostly).

limit(mech_hist, q_hist) = P phi(m_bar, pi_bar, omega_bar) where pi_bar, omega_bar are the
mechanism limits on the coarse history `mech_hist`, and m_bar is the recursion's limit under the
tilt built from pi_bar, with regressions on `q_hist`.  'full' everywhere gives the truth."""
import sys
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b")
import numpy as np
from tests.studies import ltmle_repeated_law as L
import ipsi_law_check as K

P = L.with_latent(L.BINARY.paths); w = P["p"].to_numpy(); T = 3

def hist(t, kind):
    if kind == "full":
        return K.hist(t)
    if kind == "markov":  # [W, A_{t-1}, Y_{t-1}, L_t]
        return ["W"] if t == 1 else ["W", f"A{t-1}", f"Y{t-1}", f"L{t}"]
    if kind == "baseline":
        return ["W"]
    if kind == "intercept":
        return []
    raise ValueError(kind)

def gm(values, mask, cols, fallback=None):
    if not cols:
        v = np.nan_to_num(values); return np.full(len(P), np.sum(w * mask * v) / np.sum(w * mask))
    return K.gmean(P, w, values, mask, cols, fallback=fallback)

def limit(delta, h, mech="full", q="full"):
    A = {t: P[f"A{t}"].to_numpy() for t in range(1, T + 1)}; C = {t: P[f"C{t}"].to_numpy() for t in range(1, T + 1)}
    pi, om = {}, {}
    for t in range(1, h + 1):
        r = K.risk(P, t)
        pi[t] = gm(A[t], r, hist(t, mech))
        om[t] = np.where(A[t] == 1, gm(C[t], r & (A[t] == 1), hist(t, mech)), gm(C[t], r & (A[t] == 0), hist(t, mech)))
    y = P[f"Y{h}"].to_numpy().astype(float); target = y; m = {}; mbar = {}
    for t in range(h, 0, -1):
        obs = K.risk(P, t) & (C[t] == 1)
        m1 = gm(target, obs & (A[t] == 1), hist(t, q), fallback=obs); m0 = gm(target, obs & (A[t] == 0), hist(t, q), fallback=obs)
        m[t] = (m0, m1); q1 = delta * pi[t] / (delta * pi[t] + 1 - pi[t]); mbar[t] = q1 * m1 + (1 - q1) * m0; target = mbar[t]
    phi = mbar[1].copy(); Wprev = np.ones(len(P))
    for t in range(1, h + 1):
        r = K.risk(P, t); Wprev = np.where(r, Wprev, 0.0)
        tilt = (delta * A[t] + 1 - A[t]) / (delta * pi[t] + 1 - pi[t])
        keep = r & (C[t] == 1)
        Wt = np.where(keep, Wprev * tilt / np.where(keep, om[t], 1.0), 0.0)
        Z = mbar[t + 1] if t < h else y
        mt = np.where(A[t] == 1, m[t][1], m[t][0])
        phi = phi + Wt * np.where(Wt != 0, Z - mt, 0.0)
        phi = phi + np.where(r, Wprev * delta * (m[t][1] - m[t][0]) * (A[t] - pi[t]) / (delta * pi[t] + 1 - pi[t]) ** 2, 0.0)
        Wprev = Wt
    return float(np.sum(w * phi))

truth = {(d, h): limit(d, h) for d in (0.5, 2.0) for h in (1, 2, 3)}
sd = {(d, h): K.eif(P, w, d, h)[1] for d in (0.5, 2.0) for h in (1, 2, 3)}
sd = {k: float(np.sqrt(np.sum(w * (v - truth[k]) ** 2))) for k, v in sd.items()}
print("check truth vs forward:", max(abs(truth[(d, h)] - K.forward(d, h)) for d in (0.5, 2.0) for h in (1, 2, 3)))
for label, mech, q, n in (("mechanism_correct (W-only m)", "full", "baseline", 2000),
                          ("outcome_correct (W-only pi/omega): not DR", "baseline", "full", 2000),
                          ("intercept pi/omega, full m", "intercept", "full", 2000),
                          ("markov mechanisms, full m (N3-ipsi)", "markov", "full", 8000),
                          ("full mechanisms, markov m", "full", "markov", 8000)):
    row = []
    for d in (0.5, 2.0):
        for h in (2, 3):
            lim = limit(d, h, mech, q)
            row.append(f"d={d},h={h}: {lim-truth[(d,h)]:+.4f} ({(lim-truth[(d,h)])/(sd[(d,h)]/np.sqrt(n)):+.2f} SD@{n})")
    print(label, "|", "; ".join(row))

def plug_in(delta, h, q):
    """mean of m_bar_1 with true-history mechanisms and q-history regressions, no correction."""
    A = {t: P[f"A{t}"].to_numpy() for t in range(1, T + 1)}; C = {t: P[f"C{t}"].to_numpy() for t in range(1, T + 1)}
    target = P[f"Y{h}"].to_numpy().astype(float)
    for t in range(h, 0, -1):
        r = K.risk(P, t); obs = r & (C[t] == 1)
        pi = gm(A[t], r, hist(t, "full"))
        m1 = gm(target, obs & (A[t] == 1), hist(t, q), fallback=obs); m0 = gm(target, obs & (A[t] == 0), hist(t, q), fallback=obs)
        q1 = delta * pi / (delta * pi + 1 - pi); target = q1 * m1 + (1 - q1) * m0
    return float(np.sum(w * target))

print("--- wider grid")
for d in (0.25, 4.0):
    for h in (2, 3):
        tr = limit(d, h); s = float(np.sqrt(np.sum(w * (K.eif(P, w, d, h)[1] - tr) ** 2)))
        out = [f"truth {tr:.4f} sd {s:.3f}"]
        for label, val, n in (("notDR(W pi)", limit(d, h, "baseline", "full"), 2000), ("intercept pi", limit(d, h, "intercept", "full"), 2000),
                              ("markov mech", limit(d, h, "markov", "full"), 8000), ("plug-in W-only m", plug_in(d, h, "baseline"), 2000),
                              ("history-free", K.fit(P, w, d, h, history="free")[0], 8000)):
            out.append(f"{label} {(val-tr)/(s/np.sqrt(n)):+.2f}SD@{n}")
        print(f"d={d} h={h}: " + "; ".join(out))
for d in (0.5, 2.0):
    for h in (2, 3):
        tr = limit(d, h); s = float(np.sqrt(np.sum(w * (K.eif(P, w, d, h)[1] - tr) ** 2)))
        print(f"d={d} h={h}: plug-in W-only m {(plug_in(d, h, 'baseline')-tr)/(s/np.sqrt(2000)):+.2f}SD@2000")
