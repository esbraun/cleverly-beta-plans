import numpy as np
from tests.studies import ltmle_repeated_law as L
from tests.studies.ltmle_repeated_law import followed_mask, conditional_mean, _risk, arm
M = L.BINARY
frame, wts = M.paths, M.paths["p"].to_numpy()
def mech(plan, t, kind):
    if kind in ("true", "intercept"):
        return M._sdr_mechanism(plan, t, kind)
    at = _risk(frame, t); out = np.zeros(len(frame))
    assigned = arm(plan, t, frame[f"Y{t-1}"].to_numpy())
    for w in np.unique(frame["W"]):
        s = at & (frame["W"].to_numpy() == w); m = wts[s].sum()
        pa = np.sum(wts[s]*frame[f"A{t}"].to_numpy()[s])/m; pc = np.sum(wts[s]*frame[f"C{t}"].to_numpy()[s])/m
        sel = frame["W"].to_numpy() == w
        out[sel] = (np.where(assigned == 1, pa, 1-pa)*pc)[sel]
    return out
def phi(plan, h, g):
    ratio = {t: np.where(followed_mask(frame, plan, t), 1.0, 0.0)/mech(plan, t, g) for t in range(1, h+1)}
    y = frame[f"Y{h}"].to_numpy().astype(float); value = {h+1: y}; m = {}; target = y
    for t in range(h, 0, -1):
        reg = conditional_mean(frame, wts, np.nan_to_num(target), followed_mask(frame, plan, t), M._sdr_columns(t, "full"))
        m[t] = np.where(np.isnan(reg), 0.0, reg); value[t] = m[t]
        tr = m[t].copy(); cw = np.ones(len(frame))
        for s in range(t, h+1):
            cw = cw*ratio[s]; z = value[s+1] if s < h else y
            tr = tr + np.where(cw != 0, cw*(z - m[s]), 0.0)
        target = tr
    return target
for g in ("true", "baseline", "intercept"):
    res = {}
    for plan in ("never", "always", "rule"):
        res[plan] = phi(plan, 3, g)
    def sd(x): mu = np.sum(wts*x); return np.sqrt(np.sum(wts*(x-mu)**2))
    print(g, {p: round(sd(res[p])/M.eif_sd(p, 3), 4) for p in res},
          "a-n", round(sd(res["always"]-res["never"])/M.eif_sd("always", 3, reference="never"), 4),
          "r-n", round(sd(res["rule"]-res["never"])/M.eif_sd("rule", 3, reference="never"), 4))
