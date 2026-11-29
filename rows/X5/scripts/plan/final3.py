"""Rev 3 predictions: damped solver, truncation bound 5/(sqrt(n) log n) at n = 2000, g1 inside the bound.
Usage: final3.py <law> "<cell;cell;...>"  -> population TMLE-limit bias in efficient-SD units, and the
largest static tilt score of the fit (must be < 1e-10)."""
import os, sys, numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, ipsi_sd, blocks
deltas = [0.5, 2.0]
NB = 2000
pop.BOUND = 5 / (np.sqrt(NB) * np.log(NB))
v = sys.argv[1]
MODE = os.environ.get("F3_MODE", "both")  # static | ipsi | both
KW, KM = (12, 16) if os.environ.get("F3_GRID") == "coarse" else (16, 20)
L = pop.law_S(v, KW=KW, KM=KM); nu0 = L.truth
W1, W2, W3 = L.W; W1w, W2w, W3w = L.Ww; M1, M2 = L.M
Xwa0, Xc0, Xwa_0, Xw0 = L.Xwa, L.Xc, L.Xw_a, L.Xw
GK = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
def set_pseudo(kind):
    n = len(L.p)
    if kind == "p1":
        L.Xwa = lambda AA: np.ones((n, 1)); L.Xc = lambda: np.ones((n, 1))
        L.Xw_a = lambda a: np.ones((L.nw, 1)); L.Xw = lambda: np.ones((L.nw, 1))
    else:
        L.Xwa, L.Xc, L.Xw_a, L.Xw = Xwa0, Xc0, Xwa_0, Xw0
def version(nu, tag):
    if tag == "g1": nu["G"] = ex(lg(nu0["G"]) - GK * 2 * W1w * W2w)
    if tag == "g2": nu["G"] = pop.wrong_nuisances(L, {"g"})["G"]
    if tag in ("q1", "q2") and L.hasZ:
        k = -1.5 if tag == "q1" else 2.0
        for a in (0, 1): nu["Q"][:, a] = ex(lg(nu0["Q"][:, a]) + k * (2 * a - 1))
    if tag == "q3" and L.hasZ:
        for a in (0, 1): nu["Q"][:, a] = ex(lg(nu0["Q"][:, a]) - 3.0 * (2 * a - 1) * W1w)
    if tag in ("b1", "b1x"):
        kb = 1.0 if tag == "b1" else 2.0  # b1x: the larger declared b error checked for IPSI g+b
        for a in (0, 1):
            for z in (0, 1): nu["B"][:, a, z] = ex(lg(nu0["B"][:, a, z]) + kb * 2 * (z - .5) * W1)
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
def build(cell):
    tags = cell.split("+"); nu = {a: b.copy() for a, b in nu0.items()}; pk = None
    for t in tags:
        if t.startswith("p"): pk = t
        elif t != "L1u": nu = version(nu, t)
    return nu, pk, ("lemma1" if "L1u" in tags else "plan")
if __name__ == "__main__":
    th = pop.static_fit(L, nu0, blocks); eff = static_eff(th); sd = static_sd(L, nu0, th)
    est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
    print(f"grid {KW}x{KM} mode {MODE}")
    print(f"law {v} bound {pop.BOUND:.5f} g1 kappa {GK}  static: ide iie ite | ipsi: " + " ".join(ie0))
    for c in sys.argv[2].split(";"):
        nu, pk, us = build(c); set_pseudo(pk or "p2")
        pop.TILT_SCORES.clear()
        out = f"  {c:12s} | "
        if MODE != "ipsi":
            e = static_eff(pop.static_fit(L, nu, blocks, pwrong=pk is not None, ustyle=us))
            sc = max(pop.TILT_SCORES) if pop.TILT_SCORES else 0
            out += " ".join(f"{(e[k]-eff[k])/sd[k]:+7.3f}" for k in eff) + f" (static max tilt score {sc:.0e})"
        if MODE != "static" and us == "plan" and "q3" not in c:
            try:
                est = pop.ipsi_fit(L, nu, deltas, pwrong=pk is not None); ie = pop.ipsi_effects(est, deltas)
                out += " | " + " ".join(f"{(ie[k]-ie0[k])/isd[k]:+7.3f}" for k in ie0) + f" (passes {est['_iter']}, score {est['_score']:.0e})"
            except Exception as x:
                out += f" | ipsi failed {x}"
        print(out, flush=True)
        set_pseudo("p2")
