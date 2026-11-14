"""Fall clause on C: median(20,000 gaps of m20 draws) <= 0.6 x median(2,000 gaps of m2 draws), by resampling."""
import json, sys, numpy as np
def load(fns, v):
    out = {}
    for fn in fns:
        for l in open(fn):
            r = json.loads(l)
            if r["variant"] == v: out[r["draw"]] = r["gap"]
    return np.array(list(out.values()))
rng = np.random.default_rng(35)
f2, f20 = sys.argv[1].split(","), sys.argv[2].split(",")
for v in ("shipped", "thin3"):
    g2, g20 = load(f2, v), load(f20, v)
    print(v, "draws", g2.size, g20.size, "medians %.4f %.4f ratio %.3f" % (np.median(g2), np.median(g20), np.median(g20) / np.median(g2)),
          "max20k %.4f" % g20.max(), "above0.10 at 20k", int((g20 > 0.10).sum()))
    for m2, m20 in ((40, 15), (80, 30), (160, 60), (200, 100)):
        ok = [np.median(rng.choice(g20, m20)) <= 0.6 * np.median(rng.choice(g2, m2)) for _ in range(20000)]
        print("   m2=%d m20=%d pass %.3f" % (m2, m20, np.mean(ok)))
