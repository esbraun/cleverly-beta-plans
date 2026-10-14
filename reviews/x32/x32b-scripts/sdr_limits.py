"""Population limits of SDR and of LTMLE on the X32a law under per-node nuisance patterns, h = 3.

Pattern: per node t, the outcome regression's history ('full', 'markov', 'baseline', 'outcomes')
and the mechanism kind ('true' or 'intercept').  SDR: Diaz et al. (2023) transform recursion.
LTMLE: intercept logistic fluctuation with weight 1/G_t (tmle_limit_functional's construction)."""
import sys
sys.path.insert(0, "/home/claude/cleverly-tmle")
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit
from tests.studies import ltmle_repeated_law as L

LAW = L.BINARY; P = L.with_latent(LAW.paths); w = P["p"].to_numpy()

def hcols(t, kind):
    if kind == "outcomes":
        return ["W"] + [f"Y{s}" for s in range(1, t)]
    return L.history_columns(t, kind)

def node_g(plan, t, kind):
    """g_t c_t at the plan's arm on every path: true conditionals or intercepts."""
    if kind == "true":
        full = LAW.cumulative(plan, t); prev = LAW.cumulative(plan, t - 1) if t > 1 else np.ones(len(P))
        return full / prev
    at_risk = np.ones(len(P), bool)
    for s in range(1, t):
        at_risk &= P[f"C{s}"].to_numpy() == 1
    mass = w[at_risk].sum()
    pa = np.sum(w[at_risk] * P[f"A{t}"].to_numpy()[at_risk]) / mass
    pc = np.sum(w[at_risk] * P[f"C{t}"].to_numpy()[at_risk]) / mass
    assigned = L.arm(plan, t, P[f"Y{t-1}"].to_numpy())
    return np.where(assigned == 1, pa, 1 - pa) * pc

def cm(values, mask, cols):
    out = L.conditional_mean(P, w, np.nan_to_num(values), mask, cols)
    return np.where(np.isnan(out), 0.0, out)

def sdr_limit(plan, h, q, g):
    ratio = {t: np.where(L.followed_mask(P, plan, t), 1.0, 0.0) / node_g(plan, t, g[t - 1]) for t in range(1, h + 1)}
    y = P[f"Y{h}"].to_numpy().astype(float)
    value = {h + 1: y}; m = {}; target = y
    for t in range(h, 0, -1):
        fol = L.followed_mask(P, plan, t)
        m[t] = cm(target, fol, hcols(t, q[t - 1]))
        value[t] = m[t]
        transform = m[t].copy(); W = np.ones(len(P))
        for s in range(t, h + 1):
            W = W * ratio[s]
            Z = value[s + 1] if s < h else y
            transform = transform + np.where(W != 0, W * (Z - m[s]), 0.0)
        target = transform
    return float(np.sum(w * target))

def ltmle_limit(plan, h, q, g):
    carried = P[f"Y{h}"].to_numpy().astype(float)
    G = np.ones(len(P)); Gs = {}
    for t in range(1, h + 1):
        G = G * node_g(plan, t, g[t - 1]); Gs[t] = G.copy()
    for t in range(h, 0, -1):
        fol = L.followed_mask(P, plan, t)
        reg = cm(carried, fol, hcols(t, q[t - 1]))
        off = logit(np.clip(reg, 1e-12, 1 - 1e-12)); wt = w[fol] / Gs[t][fol]; tg = carried[fol]; b = off[fol]
        sc = lambda e: float(np.sum(wt * (tg - expit(b + e))))
        eps = 0.0 if abs(sc(0.0)) < 1e-14 else brentq(sc, -10, 10, xtol=1e-14)
        carried = expit(off + eps)
    return float(np.sum(w * carried))

plans = {"never": "never", "always": "always", "rule": L.RULE}
truth = {p: LAW.counterfactual(v, 3) for p, v in plans.items()}
sd = {p: LAW.eif_sd(v, 3) for p, v in plans.items()}
sd["always_vs_never"] = LAW.eif_sd("always", 3, reference="never")
patterns = {
    "both_correct": (("full",) * 3, ("true",) * 3),
    "mechanism_correct(Q=W)": (("baseline",) * 3, ("true",) * 3),
    "outcome_correct(g=intercept)": (("full",) * 3, ("intercept",) * 3),
    "P_D2: Q full@1,2 + markov@3; g int@1,2 + true@3": (("full", "full", "markov"), ("intercept", "intercept", "true")),
    "P_D1: Q full@1 + baseline@2,3; g int@1 + true@2,3": (("full", "baseline", "baseline"), ("intercept", "true", "true")),
    "both_wrong@3 control: Q full@1,2 markov@3; g int@1,2,3": (("full", "full", "markov"), ("intercept",) * 3),
    "N3-sdr: Q markov all; g intercept": (("markov",) * 3, ("intercept",) * 3),
    "pairing Q=(W,Y<t), g true": (("outcomes",) * 3, ("true",) * 3),
}
for name, (q, g) in patterns.items():
    cells = []
    for p, v in plans.items():
        s = sdr_limit(v, 3, q, g); t = ltmle_limit(v, 3, q, g)
        cells.append(f"{p}: SDR {(s-truth[p])/(sd[p]/np.sqrt(2000)):+.2f} LTMLE {(t-truth[p])/(sd[p]/np.sqrt(2000)):+.2f}")
    s = sdr_limit("always", 3, q, g) - sdr_limit("never", 3, q, g); t = ltmle_limit("always", 3, q, g) - ltmle_limit("never", 3, q, g)
    tv = truth["always"] - truth["never"]
    cells.append(f"aVn: SDR {(s-tv)/(sd['always_vs_never']/np.sqrt(2000)):+.2f} LTMLE {(t-tv)/(sd['always_vs_never']/np.sqrt(2000)):+.2f}")
    print(f"{name} [gap/(EIF SD/sqrt 2000)] | " + "; ".join(cells))
# plug-in of the pairing learner (no correction): the SDR correction's size
for p, v in plans.items():
    carried = P["Y3"].to_numpy().astype(float)
    for t in (3, 2, 1):
        carried = cm(carried, L.followed_mask(P, v, t), hcols(t, "outcomes"))
    print(f"pairing plug-in (W,Y<t) {p}: {(np.sum(w*carried)-truth[p])/(sd[p]/np.sqrt(2000)):+.2f} SD@2000")
