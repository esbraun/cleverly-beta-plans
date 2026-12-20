import json, sys, math, numpy as np
from scipy import stats
D = json.load(open(sys.argv[1]))
F, FIS, FATT = 20.0, 160.0, 24.0
def floor(key, e, f=F, fis=FIS, fatt=FATT):
    est = key.split(":")[1].split("[")[0]
    fl = f if e["cf"] else fis
    return max(fl, fatt) if est in ("att", "atc") else fl
def upper(k, n): return 1.0 if k >= n else float(stats.beta.ppf(0.95, k + 1, n - k))
def ratio(hw, psi, rng):
    n = len(hw); r = np.mean(hw) / np.std(psi, ddof=1)
    bs = []
    for _ in range(300):
        i = rng.integers(0, n, n); bs.append(np.mean(hw[i]) / np.std(psi[i], ddof=1))
    return r, float(np.std(bs))
rng = np.random.default_rng(1)
variants = sorted({v for e in D.values() for v in e["readings"]})
mode = sys.argv[2] if len(sys.argv) > 2 else "table"
BARS = set(json.load(open(sys.argv[3]))) if len(sys.argv) > 3 else None
rows = []
for key, e in D.items():
    clab = np.array(e["clab"]); ok = np.array(e["base_ok"]); psi = np.array(e["psi"])
    mask = ok & (clab >= floor(key, e))
    if mask.sum() < 30: continue
    line = {"key": key, "role": e["role"], "n": int(mask.sum())}
    for v, r in e["readings"].items():
        cov = np.array(r["cov"])[mask]; hw = np.array(r["hw"])[mask]
        rr, rs = ratio(hw, psi[mask], rng)
        line[v] = (cov.mean(), upper(int(cov.sum()), len(cov)), rr, rs)
    rows.append(line)
if mode == "table":
    for l in sorted(rows, key=lambda l: l["key"]):
        if l["role"] != "bar": continue
        s = f'{l["key"]:34s} n{l["n"]:4d} '
        for v in ("b-1.0_k1", "b-0.5_k1", "b+0.0_k1", "b+1.0_k1", "b+0.0_k0"):
            if v in l: c, u, r, se = l[v]; s += f'| {v}: {c:.3f}/{r:.3f}±{se:.3f} '
        print(s)
# candidate rule check
print("\nper-candidate fails (bars only; cov upper95<0.94 or r+1.28se<0.97; over r-1.28se>1.10):")
for v in variants:
    fails, over, cov_all, n_all, rs = [], [], 0, 0, []
    for l in rows:
        if l["role"] != "bar" or v not in l: continue
        c, u, r, se = l[v]
        if u < 0.94: fails.append(f'{l["key"]} cov {c:.3f}')
        if r + 1.2816 * se < 0.97: fails.append(f'{l["key"]} r {r:.3f}')
        if r - 1.2816 * se > 1.10: over.append(f'{l["key"]} r {r:.3f}')
        cov_all += c * l["n"]; n_all += l["n"]; rs.append(r)
    print(v, "pooled", round(cov_all / n_all, 4), "mean r", round(float(np.mean(rs)), 4), "max r", round(float(np.max(rs)), 3), "fails", fails, "over", over)
