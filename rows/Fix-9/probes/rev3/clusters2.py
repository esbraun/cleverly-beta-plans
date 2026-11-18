"""Review 3.1, finding 5: the cluster_warning false-alarm clause and an eager control.
Declared helper: rev 3 grid (grids4, relative gap test), min_rows=3.  Eager control: rev 2's grid
(grids3, absolute gap test only), min_rows=1.  Same draws as clusters.py (20 per law and size).
Prints, per law, size and variant, the draws that warn."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids3, grids4
from cleverly.learners.density import default_density_bins


def clusters(a, e):
    cnt = np.histogram(a, e)[0]
    med = np.median(a)
    gaps = np.flatnonzero(cnt == 0)
    found = []
    for g in gaps:
        mid = 0.5 * (e[g] + e[g + 1])
        if mid > med:
            nxt = [h for h in gaps if h > g]
            stop = nxt[0] if nxt else len(cnt)
            found.append(int(cnt[g + 1:stop].sum()))
        else:
            prv = [h for h in gaps if h < g]
            start = prv[-1] + 1 if prv else 0
            found.append(int(cnt[start:g].sum()))
    return found


out = {}
for law in "GTCS":
    for n in (2000, 20000):
        res = {"declared": 0, "eager": 0}
        for d in range(20):
            a = laws.draw(law, n, 9700 * n + d + 1000 * "GTCS".index(law))["A"].to_numpy(float)
            k = default_density_bins(n)
            f3 = clusters(a, grids4.gap_edges(a, k))
            f2 = clusters(a, grids3.gap_edges(a, k))
            res["declared"] += any(s >= 3 for s in f3)
            res["eager"] += any(s >= 1 for s in f2)
        out[f"{law}_{n}"] = res
        print(law, n, res, flush=True)
json.dump(out, open("clusters2.json", "w"))
