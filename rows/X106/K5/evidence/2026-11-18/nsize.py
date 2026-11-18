"""Pilot n by plan 2.2 and judged peak-RSS cells. Usage: nsize.py (no arguments)."""
import json, numpy as np
from scipy import stats
rows = [json.loads(l) for l in open("results.jsonl")]
def pairs(label, case, n, seed=None):
    out = {}
    for r in rows:
        if r["label"] == label and r["case"] == case and r["n"] == n and (seed is None or r["seed"] == seed):
            out.setdefault(r["pair"], {})[r["arm"]] = r
    return [p for p in out.values() if set(p) == {"base", "cand"}]
def val(r, metric):
    return r["peak_rss"] if metric == "peak" else r["stages"]["fit"]["incremental_rss"]
def logs(ps, metric):  # candidate over baseline
    return np.array([np.log(val(p["cand"], metric) / val(p["base"], metric)) for p in ps])
def nneed(x, limit=1.05):
    s = np.std(x, ddof=1); gap = (np.log(limit) - x.mean()) / 2
    if gap <= 0: return "gap <= 0"
    for n in range(7, 200):
        if stats.t.ppf(0.975, n - 1) * s / np.sqrt(n) <= gap: return n
for name, label, case, n, metric in [("N1 memory pilot", "pilot", "default2", 10000, "inc"),
                                     ("N5 pilot", "pilot", "default2", 1000000, "peak"),
                                     ("N3m pilot", "pilot", "bspline", 100000, "peak"),
                                     ("N4m pilot", "pilot", "fixed", 100000, "peak")]:
    x = logs(pairs(label, case, n), metric)
    print(name, "c/b", round(float(np.exp(x.mean())), 3), "sd", round(float(x.std(ddof=1)), 4), "n", nneed(x))
for name, case, seed in [("N3m", "bspline", 541), ("N4m", "fixed", 543)]:
    ps = pairs("accept23", case, 100000, seed); x = logs(ps, "peak"); k = len(x)
    half = stats.t.ppf(0.975, k - 1) * x.std(ddof=1) / np.sqrt(k)
    b = [p["base"]["peak_rss"] / 2**20 for p in ps]; c = [p["cand"]["peak_rss"] / 2**20 for p in ps]
    excess = np.median(np.array(c) - np.array(b))
    print(name, "pairs", k, "c/b", round(float(np.exp(x.mean())), 3), "upper", round(float(np.exp(x.mean() + half)), 3),
          "base MiB", round(min(b)), "to", round(max(b)), "cand MiB", round(min(c)), "to", round(max(c)),
          "median excess MiB", round(float(excess), 1),
          "bitwise", all(p["base"]["result"].get("digest") == p["cand"]["result"].get("digest") for p in ps),
          "isolation", all(p[a]["isolation_ok"] for p in ps for a in p))
