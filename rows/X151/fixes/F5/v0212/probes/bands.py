import json, sys, numpy as np
from scipy import stats
D = json.load(open(sys.argv[1]))
def cp(k, n, a=0.01):
    lo = stats.beta.ppf(a/2, k, n-k+1) if k > 0 else 0.0
    hi = stats.beta.ppf(1-a/2, k+1, n-k) if k < n else 1.0
    return lo, hi
def get(e, v):
    r = e["readings"].get(v) or e["readings"][v.replace("_k0", "_k1")]
    return np.array(r["cov"]), np.array(r["hw"])
def pool(sel, lo, hi, v, use_cfac=False, want_labelled=True):
    k = n = 0
    for key, e in D.items():
        if not sel(key, e): continue
        c = np.array(e["cfac"] if use_cfac else e["clab"]); ok = np.array(e["base_ok"])
        m = ok & (c >= lo) & (c < hi)
        if use_cfac: m &= np.array(e["clab"]) >= 20
        cov, _ = get(e, v); k += int(cov[m].sum()); n += int(m.sum())
    return k, n
stem = lambda key: key.split(":")[1].split("[")[0]
V = ["b-1.0_k1", "b-0.5_k1", "b+0.0_k1", "b-1.0_k0", "b-0.5_k0", "b+0.0_k0"]
groups = {
 "cf arm means": lambda k, e: e["cf"] and stem(k) in ("ey1", "ey0", "ey") and e["role"] == "bar",
 "cf contrasts": lambda k, e: e["cf"] and stem(k) == "ate" and e["role"] == "bar",
 "cf ATT (bar+witness)": lambda k, e: e["cf"] and stem(k) == "att",
 "cf clustered sparse (id, bar)": lambda k, e: e["cf"] and e["id"] and e["role"] == "bar" and stem(k) != "att" and not k.startswith(("iid_", "ct_")),
}
print("== label-count bands (supported under today's rule ignored; base_ok & band)")
for g, sel in groups.items():
    bands = [(20, 80/3), (20, 40), (40, 80), (80, 1e9)] if "ATT" not in g else [(20, 24), (24, 32), (24, 48), (48, 1e9)]
    for lo, hi in bands:
        s = f"{g:32s} [{lo:.0f},{hi:.0f}) "
        for v in V:
            k, n = pool(sel, lo, hi, v)
            if n: s += f"| {v} {k/n:.4f} n{n} lo99 {cp(k,n)[0]:.3f} "
        print(s)
print("== clustered stratum: c_fac < 20 with c_lab >= 20 (sparse id cells, bars)")
for v in V:
    k, n = pool(groups["cf clustered sparse (id, bar)"], 0, 20, v, use_cfac=True)
    print(v, f"{k/n:.4f} n{n} lo99 {cp(k,n)[0]:.3f}" if n else "none")
print("== in-sample rungs (all in-sample cells, every estimand, labels ignored)")
for lo, hi in [(10, 20), (20, 40), (40, 80), (80, 160), (160, 1e9)]:
    s = f"[{lo},{hi}) "
    for v in ("b-1.0_k1", "b+0.0_k1"):
        k, n = pool(lambda key, e: not e["cf"], lo, hi, v)
        if n: s += f"| {v} {k/n:.4f} n{n} lo99 {cp(k,n)[0]:.3f} "
    print(s)
print("== in-sample rungs per cell family at b0")
for cellp in ("A3:", "A3_0.12", "IS_S0.03_3", "IS_iid_equal100_noid", "IS_L0.02_noid", "scale_IS"):
    s = f"{cellp:22s}"
    for lo, hi in [(20, 40), (40, 80), (80, 160), (160, 1e9)]:
        k, n = pool(lambda key, e: (not e["cf"]) and key.startswith(cellp), lo, hi, "b+0.0_k1")
        if n: s += f" [{lo},{hi}) {k/n:.3f} n{n}"
    print(s)
