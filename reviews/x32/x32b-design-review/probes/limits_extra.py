"""Extra limits the plan states without a number, or states for a different key.

1. IPSI one_step_necessity control (W-only m plug-in) at the contrasts vs delta = 1, h = 3.
2. IPSI informative-dropout witness: the one-step limit with omega set to 1 (dropout ignored),
   W-only m (the single_robustness positive), and with full m.
3. SDR rule_vs_never gaps of both_wrong, correction_necessity (W-only plug-in) and N3 (Markov),
   at n = 2,000 (and N3 at 8,000).
4. SDR primary truth-gate necessity: plug-in gap of the pairing key at n = 12,000, for the key
   the plan declares (Y_<t only) and the key the 'pairing' row of sdr_limits.py used (W, Y_<t).
"""
import sys, io, contextlib
HERE = "/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b-review"
sys.path.insert(0, HERE)
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import ipsi_limits as IL
    import sdr_limits as S
import ipsi_law_check as K
from tests.studies import ltmle_repeated_law as L

P, w = IL.P, IL.w

def eif_curve(d, h):
    psi, phi, _ = K.eif(P, w, d, h)
    return psi, phi

# 1 ------------------------------------------------------------------ IPSI contrasts
print("1. IPSI one_step_necessity contrast limits (h=3, EIF-SE units)")
for h in (2, 3):
    psi1, phi1 = eif_curve(1.0, h)
    pl1 = IL.plug_in(1.0, h, "baseline")
    for d in (0.5, 2.0):
        psid, phid = eif_curve(d, h)
        sd_c = float(np.sqrt(np.sum(w * ((phid - phi1) - (psid - psi1)) ** 2)))
        sd_m = float(np.sqrt(np.sum(w * (phid - psid) ** 2)))
        gap_c = (IL.plug_in(d, h, "baseline") - pl1) - (psid - psi1)
        gap_m = IL.plug_in(d, h, "baseline") - psid
        print(f"  h={h} d={d}: mean gap {gap_m/(sd_m/np.sqrt(2000)):+.2f} SE@2000; contrast vs 1 gap {gap_c/(sd_c/np.sqrt(2000)):+.2f} SE@2000; natural-course plug-in gap {(pl1-psi1)/(float(np.sqrt(np.sum(w*(phi1-psi1)**2)))/np.sqrt(2000)):+.2f}")

# 2 ------------------------------------------------------------------ dropout ignored
def limit_omega(delta, h, q, omega_one):
    T = 3
    A = {t: P[f"A{t}"].to_numpy() for t in range(1, T + 1)}; C = {t: P[f"C{t}"].to_numpy() for t in range(1, T + 1)}
    pi, om = {}, {}
    for t in range(1, h + 1):
        r = K.risk(P, t)
        pi[t] = IL.gm(A[t], r, IL.hist(t, "full"))
        if omega_one:
            om[t] = np.ones(len(P))
        else:
            om[t] = np.where(A[t] == 1, IL.gm(C[t], r & (A[t] == 1), IL.hist(t, "full")), IL.gm(C[t], r & (A[t] == 0), IL.hist(t, "full")))
    y = P[f"Y{h}"].to_numpy().astype(float); target = y; m = {}; mbar = {}
    for t in range(h, 0, -1):
        obs = K.risk(P, t) & (C[t] == 1)
        m1 = IL.gm(target, obs & (A[t] == 1), IL.hist(t, q), fallback=obs); m0 = IL.gm(target, obs & (A[t] == 0), IL.hist(t, q), fallback=obs)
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

print("2. IPSI one-step limit with omega := 1 (dropout weights dropped), EIF-SE@2000")
for d in (0.5, 1.0, 2.0):
    for h in (2, 3):
        psi, phi = eif_curve(d, h); sd = float(np.sqrt(np.sum(w * (phi - psi) ** 2)))
        a = limit_omega(d, h, "baseline", True); b = limit_omega(d, h, "full", True); c = limit_omega(d, h, "baseline", False)
        print(f"  d={d} h={h}: W-only m, omega=1: {(a-psi)/(sd/np.sqrt(2000)):+.2f}; full m, omega=1: {(b-psi)/(sd/np.sqrt(2000)):+.2f}; W-only m, omega correct: {(c-psi)/(sd/np.sqrt(2000)):+.2f}")

# 3 ------------------------------------------------------------------ SDR rule_vs_never
print("3. SDR rule_vs_never gaps (EIF-SE)")
sd_rvn = L.BINARY.eif_sd(L.RULE, 3, reference="never")
tv = S.truth["rule"] - S.truth["never"]
for name, q, g, n in (("both_wrong (Q=W, g=int)", ("baseline",) * 3, ("intercept",) * 3, 2000),
                      ("N3 (Q=markov, g=int)", ("markov",) * 3, ("intercept",) * 3, 8000)):
    s = S.sdr_limit(L.RULE, 3, q, g) - S.sdr_limit("never", 3, q, g)
    print(f"  {name}: rule_vs_never {(s - tv)/(sd_rvn/np.sqrt(n)):+.2f} SE@{n}")
def plug(plan, keyfun):
    carried = S.P["Y3"].to_numpy().astype(float)
    for t in (3, 2, 1):
        cols = keyfun(t); fol = L.followed_mask(S.P, plan, t)
        if not cols:
            carried = np.full(len(S.P), np.sum(S.w * fol * np.nan_to_num(carried)) / np.sum(S.w * fol))
        else:
            carried = S.cm(carried, fol, cols)
    return float(np.sum(S.w * carried))
base = lambda t: ["W"]
yonly = lambda t: [f"Y{s}" for s in range(1, t)]
wy = lambda t: ["W"] + [f"Y{s}" for s in range(1, t)]
g = plug(L.RULE, base) - plug("never", base) - tv
print(f"  correction_necessity (W-only plug-in): rule_vs_never {g/(sd_rvn/np.sqrt(2000)):+.2f} SE@2000")
sd_avn = S.sd["always_vs_never"]; tva = S.truth["always"] - S.truth["never"]
g = plug("always", base) - plug("never", base) - tva
print(f"  correction_necessity (W-only plug-in): always_vs_never {g/(sd_avn/np.sqrt(2000)):+.2f} SE@2000")

# 4 ------------------------------------------------------------------ pairing plug-in at 12,000
print("4. SDR primary plug-in gap at n=12,000, every horizon (EIF-SE)")
for keyname, kf in (("Y_<t (declared)", yonly), ("W,Y_<t (sdr_limits 'pairing')", wy)):
    out = []
    for h in (1, 2, 3):
        for p in ("never", "always", L.RULE):
            if p == L.RULE and h == 1:
                continue
            carried = S.P[f"Y{h}"].to_numpy().astype(float)
            for t in range(h, 0, -1):
                cols = kf(t); fol = L.followed_mask(S.P, p, t)
                carried = np.full(len(S.P), np.sum(S.w * fol * np.nan_to_num(carried)) / np.sum(S.w * fol)) if not cols else S.cm(carried, fol, cols)
            tr = L.BINARY.counterfactual(p, h); sd = L.BINARY.eif_sd(p, h)
            out.append(f"{p}@{h} {(np.sum(S.w*carried)-tr)/(sd/np.sqrt(12000)):+.2f}")
    print(f"  {keyname}: " + ", ".join(out))
