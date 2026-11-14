import numpy as np, sys, json
sys.path.insert(0, "/tmp/claude-0/fix9-review")
import law, grids, mm
from outlier import gap
from cleverly.learners.density import default_density_bins
def slopes_inner(p, edges):
    s = mm.slopes(p, edges)
    w = np.diff(edges); m = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(all="ignore"):
        ell = np.log(np.clip(p, 1e-300, None) / w[None, :]); sec = np.diff(ell, axis=1) / np.diff(m)[None, :]
    s[:, -1] = sec[:, -2]; s[:, 0] = sec[:, 1]
    return s
dens_inner = lambda p, e, v: mm.mm_density(p, e, v, s=slopes_inner(p, e))
for n in (2000, 20000):
    for d in range(2):
        f = law.draw(n, 777 * n + d); w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A")); c = law.c_of(w1, w2)
        k = default_density_bins(n); mask = np.ones(n, bool); mask[0] = False
        b = a.copy(); b[0] = c[0] + 25.0
        print(json.dumps(dict(n=n, d=d,
            clean_minmod=round(gap(grids.hybrid_edges(a, k), mm.mm_density, a, c, w1, w2, mask), 4),
            clean_inner_tail=round(gap(grids.hybrid_edges(a, k), dens_inner, a, c, w1, w2, mask), 4),
            outlier_minmod=round(gap(grids.hybrid_edges(b, k), mm.mm_density, b, c, w1, w2, mask), 4),
            outlier_inner_tail=round(gap(grids.hybrid_edges(b, k), dens_inner, b, c, w1, w2, mask), 4))))
