import numpy as np, laws, grids3, grids4
from cleverly.learners.density import default_density_bins
for law in "GCST":
    for n in (2000, 20000):
        ch = 0; one3 = one4 = 0
        for d in range(20):
            f = laws.draw(law, n, 9100 * n + d + "GTCS".index(law) * 100000)
            a = f["A"].to_numpy(float); K = default_density_bins(n)
            e3 = grids3.gap_edges(a, K); e4 = grids4.gap_edges(a, K)
            c3 = np.histogram(a, e3)[0]; c4 = np.histogram(a, e4)[0]
            one3 += np.sum((c3 > 0) & (c3 < 5)); one4 += np.sum((c4 > 0) & (c4 < 5))
            ch += not np.array_equal(e3, e4)
        print(law, n, "draws changed", ch, "/20; bins with 1-4 rows: v3", one3, "v4", one4)
