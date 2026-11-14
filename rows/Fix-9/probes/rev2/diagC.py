import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids2, grids3, recon
from cleverly.learners.density import bin_edges, default_density_bins
law, n = "C", 20000
d = int(sys.argv[1]) if len(sys.argv) > 1 else 0
f = laws.draw(law, n, 5150 * n + d + 2 * 100000)
w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
c = laws.c_of(w1, w2); rt = laws.r0(law, a, w1, w2)
K = default_density_bins(n)
for name, e in (("equal", bin_edges(a, K)), ("v2", grids2.robust_edges(a, K, 20, 1.0)), ("v3", grids3.gap_edges(a, K, 20, 1.0))):
    p = laws.bin_probs(law, e, c)
    rn = laws.ratio_from(law, lambda v: recon.v2(p, e, v), a)
    err2 = (rn - rt) ** 2
    far = a > 10
    print(name, "B", e.size - 1, "far rows", far.sum(), "share of sq err far", round(err2[far].sum() / err2.sum(), 3),
          "gap", round(np.sqrt(err2.mean()) / 2.573, 4))
    top = e[e > 3]
    print("  edges>3:", np.round(top, 2)[:40])
    cnt = np.histogram(a, e)[0]
    print("  counts top:", cnt[e[:-1] > 3][:40])
    worst = np.argsort(err2)[-5:]
    print("  worst a, rn, rt:", [(round(a[i], 2), round(rn[i], 3), round(rt[i], 3)) for i in worst])
