"""Robustness table on law S / S0 with declared perturbed-oracle wrong nuisances."""
import sys, itertools, json, numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, ipsi_sd, blocks
v = sys.argv[1]; deltas = [float(x) for x in sys.argv[2].split(",")]; KW, KM = int(sys.argv[3]), int(sys.argv[4])
spec = json.loads(sys.argv[5])  # e.g. {"g":[-2,"W12"],"q":[-1.5,"A"],"b":[1,"ZW1"],"h":[1.5,"M1"],"r":[1.5,"M1"],"p":"const"}
fam = sys.argv[6] if len(sys.argv) > 6 else "both"
L = pop.law_S(v, KW=KW, KM=KM); nu0 = L.truth
W1, W2, W3 = L.W; W1w, W2w, W3w = L.Ww; M1, M2 = L.M
wd = {"W1": W1w, "W2": W2w, "W3": W3w - .5, "W12": 2 * W1w * W2w}
bd = {"M2": lambda a, z: M2 - .7, "Z": lambda a, z: (z - .5) + 0 * M2, "ZW1": lambda a, z: (z - .5) * W1 * 2 + 0 * M2,
      "AZ": lambda a, z: (a - .5) * (z - .5) * 4 + 0 * M2, "W1": lambda a, z: W1 + 0 * M2}
md = {"M1": 2 * M1 - 1.0, "M2": M2 - .7, "M1W1": (2 * M1 - 1) * W1}
Xwa0, Xc0, Xwa_0, Xw0 = L.Xwa, L.Xc, L.Xw_a, L.Xw
def set_pseudo(kind):
    n = len(L.p)
    if kind == "const":
        L.Xwa = lambda AA: np.ones((n, 1)); L.Xc = lambda: np.ones((n, 1))
        L.Xw_a = lambda a: np.ones((L.nw, 1)); L.Xw = lambda: np.ones((L.nw, 1))
    else:
        L.Xwa, L.Xc, L.Xw_a, L.Xw = Xwa0, Xc0, Xwa_0, Xw0
def build(which):
    nu = {a: b.copy() for a, b in nu0.items()}
    if "g" in which: k, d = spec["g"]; nu["G"] = ex(lg(nu0["G"]) + k * wd[d])
    if "q" in which and L.hasZ:
        k, d = spec["q"]
        for a in (0, 1): nu["Q"][:, a] = ex(lg(nu0["Q"][:, a]) + k * ((2 * a - 1) * np.ones(L.nw) if d == "A" else wd[d]))
    if "b" in which:
        k, d = spec["b"]
        for a in (0, 1):
            for z in (0, 1): nu["B"][:, a, z] = ex(lg(nu0["B"][:, a, z]) + k * bd[d](a, z))
    if "h" in which:
        if spec["h"] == "GLMW":
            nu["H"] = pop.wrong_nuisances(L, {"h"}, "h")["H"]
        else:
            k, d = spec["h"]; h1 = ex(lg(nu0["H"][:, 1]) + k * md[d]); nu["H"] = np.stack([1 - h1, h1], 1)
    if "r" in which and L.hasZ:
        k, d = spec["r"]
        for a in (0, 1):
            r1 = ex(lg(nu0["R"][:, a, 1]) + k * md[d]); nu["R"][:, a, 1], nu["R"][:, a, 0] = r1, 1 - r1
    return nu
th = pop.static_fit(L, nu0, blocks); eff = static_eff(th); sd = static_sd(L, nu0, th)
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
names = "gqhrb" if L.hasZ else "ghb"
cells = [(k,) for k in names + "p"] + list(itertools.combinations(names + "p", 2))
print(f"law {v} deltas {deltas} spec {spec}")
print("cell  | static ide iie ite | ipsi " + " ".join(ie0))
for c in cells:
    nu = build(set(c)); pk = spec["p"] if "p" in c else None; set_pseudo(pk or "main")
    out = f"  {'+'.join(c):5s} |"
    if fam in ("both", "static"):
        e = static_eff(pop.static_fit(L, nu, blocks, pwrong=pk is not None))
        out += " ".join(f"{(e[k]-eff[k])/sd[k]:+6.2f}" for k in eff) + " |"
    if fam in ("both", "ipsi"):
        try:
            est = pop.ipsi_fit(L, nu, deltas, pwrong=pk is not None); ie = pop.ipsi_effects(est, deltas)
            out += " ".join(f"{(ie[k]-ie0[k])/isd[k]:+6.2f}" for k in ie0) + f"  it {est['_iter']} sc {est['_score']:.0e}"
        except Exception as ex_:
            out += f" ipsi failed {ex_}"
    print(out)
set_pseudo("main")
