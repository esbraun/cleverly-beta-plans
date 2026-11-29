import sys, itertools, numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, ipsi_sd, blocks, deltas
v = sys.argv[1]; pairs = sys.argv[2].split(","); KW, KM = int(sys.argv[3]), int(sys.argv[4])
L = pop.law_S(v, KW=KW, KM=KM); nu0 = L.truth
th = pop.static_fit(L, nu0, blocks); eff = static_eff(th); sd = static_sd(L, nu0, th)
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0)
W1, W2, W3 = L.W; W1w, W2w, W3w = L.Ww; M1, M2 = L.M
Xwa0, Xc0, Xwa_0, Xw0 = L.Xwa, L.Xc, L.Xw_a, L.Xw
def set_pseudo(kind):
    n = len(L.p)
    if kind == "const":
        L.Xwa = lambda AA: np.ones((n, 1)); L.Xc = lambda: np.ones((n, 1))
        L.Xw_a = lambda a: np.ones((L.nw, 1)); L.Xw = lambda: np.ones((L.nw, 1))
    else:
        L.Xwa, L.Xc, L.Xw_a, L.Xw = Xwa0, Xc0, Xwa_0, Xw0
wd = {"W1": W1w, "W2": W2w, "W3": W3w - .5, "W12": 2 * W1w * W2w}
bd = {"M2": lambda a, z: M2 - .7, "M1": lambda a, z: M1 - .5 + 0 * a, "Z": lambda a, z: (z - .5) + 0 * M2,
      "W1": lambda a, z: W1 + 0 * a, "AM2": lambda a, z: a * (M2 - .7), "ZW1": lambda a, z: (z - .5) * W1 * 2 + 0 * M2,
      "M2W1": lambda a, z: (M2 - .7) * W1 + 0 * a, "M1W2": lambda a, z: (M1 - .5) * W2 * 2 + 0 * a,
      "AZ": lambda a, z: (a - .5) * (z - .5) * 4 + 0 * M2}
opts = {
    "g": [("g", k, d) for d in wd for k in (-2.0, 2.0)],
    "q": [("q", k, d) for d in list(wd) + ["A"] for k in (-2.0, 2.0)],
    "G": [("g", k, d) for d in wd for k in (-3.0, -2.5, 2.5, 3.0)],
    "Q": [("q", k, d) for d in list(wd) + ["A"] for k in (-3.0, -1.5, 1.5, 3.0)],
    "B": [("b", k, d) for d in ("Z", "ZW1", "AZ", "W1", "M1W2") for k in (-2.0, -1.0, 1.0, 2.0)],
    "b": [("b", k, d) for d in bd for k in (-3.0, 3.0)],
    "p": [("p", 0, "const"), ("p", 0, "main")],
}
def build(spec):
    nu = {a: b.copy() for a, b in nu0.items()}; pk = None
    for kind, k, d in spec:
        if kind == "g": nu["G"] = ex(lg(nu0["G"]) + k * wd[d])
        if kind == "q":
            for a in (0, 1):
                f = (2 * a - 1) * np.ones(L.nw) if d == "A" else wd[d]
                nu["Q"][:, a] = ex(lg(nu0["Q"][:, a]) + k * f)
        if kind == "b":
            for a in (0, 1):
                for z in (0, 1): nu["B"][:, a, z] = ex(lg(nu0["B"][:, a, z]) + k * bd[d](a, z))
        if kind == "p": pk = d
    return nu, pk
fam = sys.argv[5]  # static or ipsi
for pair in pairs:
    best = []
    for spec in itertools.product(*[opts[x] for x in pair]):
        nu, pk = build(spec); set_pseudo(pk or "main")
        try:
            _ = 0
            pass
        except Exception:
            continue
        if fam == "static":
            e = static_eff(pop.static_fit(L, nu, blocks, pwrong=pk is not None)); r = {k: (e[k] - eff[k]) / sd[k] for k in eff}
        else:
            try:
                est = pop.ipsi_fit(L, nu, deltas, pwrong=pk is not None); ie = pop.ipsi_effects(est, deltas)
            except Exception:
                continue
            if est["_score"] > 1e-9: continue
            r = {k: (ie[k] - ie0[k]) / isd[k] for k in ie0}
        k = max(r, key=lambda x: abs(r[x])); best.append((abs(r[k]), k, r[k], spec))
    best.sort(key=lambda x: -x[0])
    print(f"{fam} {v} pair {pair}: top 3")
    for b in best[:3]: print(f"    {b[2]:+.2f} SD on {b[1]:8s}  spec {b[3]}")
    mod = [b for b in best if all(abs(s[1]) <= 1.5 for s in b[3])]
    print("    moderate (|kappa| <= 1.5):")
    for b in mod[:4]: print(f"    {b[2]:+.2f} SD on {b[1]:8s}  spec {b[3]}")
    set_pseudo("main")
