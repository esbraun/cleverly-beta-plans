"""Exact bin masses on the lrn.py draws, cached in the dread.py format.  argv: law n draws"""
import sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids3
from cleverly.learners.density import bin_edges, default_density_bins
law, n, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); K = default_density_bins(n)
for d in range(draws):
    f = laws.draw(law, n, 9100 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A")); c = laws.c_of(w1, w2)
    for g, e in (("equal", bin_edges(a, K)), ("v3", grids3.gap_edges(a, K, 20, 1.0))):
        np.savez_compressed(f"/tmp/claude-0/fix9-plan/cache/exact_{law}_{n}_{d}_{g}.npz", p=laws.bin_probs(law, e, c), e=e, a=a, w1=w1, w2=w2)
