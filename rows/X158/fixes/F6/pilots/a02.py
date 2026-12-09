"""Pilot 2 reading: per cell and pair, coverage (all fits and supported-only) of each candidate,
paired differences against the one-step with paired MCSE, and coverage by node-Kish floor."""
import glob, json, sys
from collections import defaultdict
import numpy as np
Z = 1.959964
d = defaultdict(list)
for f in sorted(glob.glob("p02/*.jsonl")):
    for l in open(f):
        r = json.loads(l)
        for x in r["rows"]:
            d[(r["cell"], x["h"], x["a0"])].append(x)
C = {"tmle": ("tmle", "tmle_se"), "os": ("os", "os_se"), "w*": ("w", "w_se_star"),
     "w0": ("w", "w_se_init"), "osV3": ("os", "os_se_v3"), "wV3": ("w", "w_se_v3")}
def cov(xs, k):
    m, s = C[k]; return np.array([abs(x[m] - x["T"]) <= Z * x[s] for x in xs], float)
for key in sorted(d):
    xs = d[key]; R = len(xs)
    sup = [x for x in xs if x["label"] == "supported"]
    o = cov(xs, "os")
    line = f"{key} R={R} sup={len(sup)} nodeKish={np.median([x['node_kish'] for x in xs]):.0f} pop={xs[0]['pop_kish']:.0f}"
    for k in C:
        c = cov(xs, k); dd = c - o
        line += f" | {k} {c.mean():.3f} (d {dd.mean():+.3f}±{dd.std(ddof=1)/np.sqrt(R):.3f})"
    if sup and len(sup) < R:
        line += f" | sup: tmle {cov(sup,'tmle').mean():.3f} w0 {cov(sup,'w0').mean():.3f}"
    print(line)
print("\nw0 coverage by node-Kish band (all cells and pairs pooled)")
allx = [x for xs in d.values() for x in xs]
nk = np.array([x["node_kish"] for x in allx]); c = cov(allx, "w0"); co = cov(allx, "os"); ct = cov(allx, "tmle")
for lo, hi in [(0, 20), (20, 35), (35, 50), (50, 65), (65, 80), (80, 120), (120, 200), (200, 1e9)]:
    m = (nk >= lo) & (nk < hi)
    if m.sum():
        print(f"  [{lo},{hi}) n={m.sum()} w0 {c[m].mean():.3f}±{np.sqrt(c[m].mean()*(1-c[m].mean())/m.sum()):.3f} os {co[m].mean():.3f} tmle {ct[m].mean():.3f}")
