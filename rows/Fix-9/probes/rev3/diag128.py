import json, sys, numpy as np
import laws, grids3, grids4, rread, pkgmass
from cleverly.learners.density import default_density_bins
law, n, d = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bound = json.load(open("truth2.json"))[law][1]
f = laws.draw(law, n, 5150 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A")); c = laws.c_of(w1, w2); rt = laws.r0(law, a, w1, w2)
K = default_density_bins(n)
for g, fn in (("v3", grids3.gap_edges), ("v4", grids4.gap_edges)):
    e = fn(a, K); occ = np.histogram(a, e)[0] > 0; cnt = np.histogram(a, e)[0]
    pp = pkgmass.through_package(laws.bin_probs(law, e, c))
    rn = laws.ratio_from(law, lambda v: rread.rpoly(pp, e, v, occ), a)
    err2 = (rn - rt) ** 2; top = np.argsort(err2)[::-1][:5]
    ib = np.searchsorted(e, a, side="right") - 1
    print(g, "err %.4f" % (np.sqrt(err2.mean()) / bound), "top5 share %.2f" % (err2[top].sum() / err2.sum()))
    for i in top[:3]:
        b = ib[i]
        print("   a %.2f r0 %.3g rn %.3g bin %d [%.2f, %.2f] rows %d; next bins rows %s widths %s" % (a[i], rt[i], rn[i], b, e[b], e[b + 1], cnt[b], cnt[b - 2:b + 3].tolist(), np.round(np.diff(e)[b - 2:b + 3], 2).tolist()))
