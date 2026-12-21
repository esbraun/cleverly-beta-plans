"""Family forecast of the registered sparse-arm-support gates at sized N (plan 6.2), per candidate."""
import json, math, sys
sys.path.insert(0, "<scratch>/wt-read/rows/X151/fixes/F5/v0212")
import d2_select as d2
from scipy import stats
s = d2.d1._study()
SP = "<scratch>/diag5c"
D = {b: json.load(open(f"{SP}/diag_{b}.json")) for b in ("dev", "held")}
T = {b: json.load(open(f"{SP}/diag_d1_{b}.json"))["today"] for b in ("dev", "held")}
import os; TGT = float(os.environ.get("TGT", "0.9"))
TARGET = {"S:scale_L0.0065_noid": 3200, "S:scale_L0.0065_id": 2800, "S:scale_rigidQ": 3600, "S:scale_noise30": 3200}
def point(n, k, r, sb, share, N, g):
    Ns = int(round(N * share)); p = float(stats.binom.sf(s.xstar(Ns) - 1, Ns, k / n))
    if g: p *= float(stats.norm.cdf((r - s.RATIO_BAR) / (sb * math.sqrt(n / Ns)) - s.Z_CONF))
    return p
def pred(n, k, r, sb, share, N, g):
    Ns = N * share; p = s.p_coverage(k, n, Ns)
    if g: p *= s.p_ratio(r, sb, n, Ns)
    return p
def reading(src, key, rd):
    if key == "today":
        x = T[src]["readings"].get(rd) or D[src]["K0_2.42|weighted|+0.0"]["readings"].get(rd)
    else:
        x = D[src][key]["readings"].get(rd)
    return x
for key in ("today", "none|weighted|+0.0", "K1_2.42|weighted|+0.0", "K0_2.42|weighted|+0.0"):
    for basis in ("held", "pooled"):
        prod_pt = prod_pr = 1.0; low = []; extra = 0; unread = []
        for cell, est, g, R, nmax in d2.gated_readings():
            rd = f"{cell}:{est}"
            xs = [reading(b, key, rd) for b in (("held",) if basis == "held" else ("dev", "held"))]
            if any(x is None or x["n"] < 200 for x in xs):
                unread.append(rd); continue
            n = sum(x["n"] for x in xs); k = sum(x["k"] for x in xs)
            w = [1 / x["ratio_se"] ** 2 for x in xs]; r = sum(wi * x["ratio"] for wi, x in zip(w, xs)) / sum(w)
            sb = math.sqrt(1 / sum(w)) * math.sqrt(n)  / math.sqrt(n)  # SE of pooled ratio
            share = sum(x["share"] for x in xs) / len(xs)
            base = max(R, TARGET.get(cell, R))
            N = None
            for NN in range(base, nmax + 1, 400):
                if point(n, k, r, sb, share, NN, g) >= TGT: N = NN; break
            NN = N or nmax
            p1, p2 = point(n, k, r, sb, share, NN, g), pred(n, k, r, sb, share, NN, g)
            prod_pt *= p1; prod_pr *= p2; extra += NN - R
            if p2 < 0.95 or N is None: low.append(f"{rd} N={NN}{'(cap)' if N is None else ''} pt={p1:.3f} pred={p2:.3f} cov={k/n:.3f} r={r:.3f}")
        print(f"{key:24s} {basis:6s} product plug-in {prod_pt:.3f} predictive {prod_pr:.3f} | added draws {extra} | unread {unread}")
        for l in low: print("      ", l)
