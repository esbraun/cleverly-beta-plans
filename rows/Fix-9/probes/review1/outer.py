import numpy as np, sys
sys.path.insert(0, "/tmp/claude-0/fix9-review")
import grids, law
from cleverly.learners.density import bin_edges, default_density_bins
for n in (2000, 8000, 32000, 128000):
    a = law.draw(n, 5 + n)["A"].to_numpy()
    k = default_density_bins(n); e0 = bin_edges(a, k); h = (e0[-1] - e0[0]) / k
    e = grids.hybrid_edges(a, k)
    w = np.diff(e); cnt = np.histogram(a, e)[0]
    lim = w > h * 1.0001
    core = np.isin(np.round(e[:-1], 12), np.round(e0[:-1], 12)) & np.isin(np.round(e[1:], 12), np.round(e0[1:], 12))
    cl = lim & ~core
    print(n, "K", k, "B", e.size - 1, "count-limited bins", int(cl.sum()), "rows in them", int(cnt[cl].sum()), "share", round(cnt[cl].sum() / n, 5), "n^-2/3", round(n ** (-2 / 3), 5))
