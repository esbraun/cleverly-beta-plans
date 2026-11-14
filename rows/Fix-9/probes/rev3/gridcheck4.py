"""Rev-3 grid (relative gap bins, per-stretch floor) at default and oracle core counts, n = 200 to 20,000."""
import json, math, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids3, grids4
from cleverly.learners.density import bin_edges, default_density_bins
ok = lambda n: math.ceil(320 * (n / 2000.0) ** (2.0 / 3.0))
for law in ("G", "C", "S"):
    for n, K in ((200, 20), (2000, default_density_bins(2000)), (2000, ok(2000)), (20000, default_density_bins(20000)), (20000, ok(20000))):
        a = laws.draw(law, n, 11 + n)["A"].to_numpy()
        core = bin_edges(a, K); e = grids4.gap_edges(a, K)
        cnt = np.histogram(a, e)[0]; w = np.diff(e)
        h = (core[K - 1] - core[1]) / (K - 2)
        kept = bool(np.all(np.isin(np.round(core, 12), np.round(e, 12))))
        nz = cnt[cnt > 0]
        print(json.dumps(dict(law=law, n=n, K=K, rows_per_core=round(n / K, 1), B=int(e.size - 1), core_kept=kept,
                              min_nonempty=int(nz.min()), gap_bins=int((cnt == 0).sum()),
                              bins_below_20=int(((cnt > 0) & (cnt < 20)).sum()), max_w_over_h=round(float(w.max() / h), 1))))
