"""Plan 3.7: isolated dose clusters found by the rev 3 grid's gap bins.  For laws G, T, C, S at
2,000 and 20,000 (20 draws each, the rep seeds of laws.draw), the grid of grids4.gap_edges at the
default core count; a gap bin is a bin of the grid that holds no observation.  A cluster is the
set of observations beyond a gap bin on its outer side (away from the median), up to the next gap
bin.  Reports, per law and n, the number of draws with any cluster and the cluster sizes seen."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids4
from cleverly.learners.density import default_density_bins
out = {}
for law in "GTCS":
    for n in (2000, 20000):
        sizes, any_ = [], 0
        for d in range(20):
            a = laws.draw(law, n, 9700 * n + d + 1000 * "GTCS".index(law))["A"].to_numpy(float)
            e = grids4.gap_edges(a, default_density_bins(n))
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
            if found:
                any_ += 1
            sizes += found
        out[f"{law}_{n}"] = {"draws_with_cluster": any_, "sizes": sorted(sizes)}
        print(law, n, any_, sorted(sizes), flush=True)
json.dump(out, open("clusters.json", "w"))
