"""Predicted TMLE-limit bias (in EIF SD units at n = 2000) for every declared robustness cell."""
import sys, numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, ipsi_sd, blocks
deltas = [0.5, 2.0]
v = sys.argv[1]; KW, KM = int(sys.argv[2]), int(sys.argv[3])
L = pop.law_S(v, KW=KW, KM=KM); nu0 = L.truth
W1, W2, W3 = L.W; W1w, W2w, W3w = L.Ww; M1, M2 = L.M
Xwa0, Xc0, Xwa_0, Xw0 = L.Xwa, L.Xc, L.Xw_a, L.Xw
def set_pseudo(kind):
    n = len(L.p)
    if kind == "p1":
        L.Xwa = lambda AA: np.ones((n, 1)); L.Xc = lambda: np.ones((n, 1))
        L.Xw_a = lambda a: np.ones((L.nw, 1)); L.Xw = lambda: np.ones((L.nw, 1))
    else:
        L.Xwa, L.Xc, L.Xw_a, L.Xw = Xwa0, Xc0, Xwa_0, Xw0
def version(nu, tag):
    if tag == "g1": nu["G"] = ex(lg(nu0["G"]) - 2.0 * 2 * W1w * W2w)
    if tag == "g2": nu["G"] = pop.wrong_nuisances(L, {"g"})["G"]
    if tag in ("q1", "q2") and L.hasZ:
        k = -1.5 if tag == "q1" else 2.0
        for a in (0, 1): nu["Q"][:, a] = ex(lg(nu0["Q"][:, a]) + k * (2 * a - 1))
    if tag == "b1":
        for a in (0, 1):
            for z in (0, 1): nu["B"][:, a, z] = ex(lg(nu0["B"][:, a, z]) + 1.0 * 2 * (z - .5) * W1)
    if tag == "b4":
        for a in (0, 1):
            for z in (0, 1): nu["B"][:, a, z] = ex(lg(nu0["B"][:, a, z]) + 1.0 * (M2 - .7) * W1)
    if tag == "b2": nu["B"] = pop.wrong_nuisances(L, {"b"}, "b")["B"]
    if tag == "b3": nu["B"] = pop.wrong_nuisances(L, {"b"})["B"]
    if tag == "h1": nu["H"] = pop.wrong_nuisances(L, {"h"}, "h")["H"]
    if tag == "h2": nu["H"] = pop.wrong_nuisances(L, {"h"})["H"]
    if tag == "r1" and L.hasZ:
        for a in (0, 1):
            r1 = ex(lg(nu0["R"][:, a, 1]) + 1.5 * (2 * M1 - 1)); nu["R"][:, a, 1], nu["R"][:, a, 0] = r1, 1 - r1
    return nu
th = pop.static_fit(L, nu0, blocks); eff = static_eff(th); sd = static_sd(L, nu0, th)
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
cells = sys.argv[4].split(";")
print(f"law {v}  grid {KW}x{KM}   static: ide iie ite | ipsi: " + " ".join(ie0))
for c in cells:
    tags = c.split("+"); nu = {a: b.copy() for a, b in nu0.items()}; pk = None
    for t in tags:
        if t.startswith("p"): pk = t
        else: nu = version(nu, t)
    set_pseudo(pk or "p2")
    us = "lemma1" if "L1u" in tags else "plan"
    e = static_eff(pop.static_fit(L, nu, blocks, pwrong=pk is not None, ustyle=us))
    out = f"  {c:12s} | " + " ".join(f"{(e[k]-eff[k])/sd[k]:+6.2f}" for k in eff)
    if us == "plan":
        try:
            est = pop.ipsi_fit(L, nu, deltas, pwrong=pk is not None); ie = pop.ipsi_effects(est, deltas)
            out += " | " + " ".join(f"{(ie[k]-ie0[k])/isd[k]:+7.3f}" for k in ie0) + f"  (sc {est['_score']:.0e})"
        except Exception as x:
            out += f" | ipsi failed {x}"
    print(out)
    set_pseudo("p2")
