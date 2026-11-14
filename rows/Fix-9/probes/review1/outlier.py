import numpy as np, sys, json
sys.path.insert(0, "/tmp/claude-0/fix9-review")
import law, grids, mm
from scipy.stats import norm
from cleverly.learners.density import bin_edges, default_density_bins
SD0 = 2.1803
def bin_probs(edges, c):
    inner = edges[1:-1]
    F = norm.cdf((inner[None, :] - c[:, None]) / law.SIGMA)
    cdf = np.column_stack([np.zeros_like(c), F, np.ones_like(c)])
    return np.clip(np.diff(cdf, axis=1), 1e-300, None)
def step(p, e, v):
    w = np.diff(e); idx = np.clip(np.digitize(v, e) - 1, 0, w.size - 1)
    inside = (v >= e[0]) & (v <= e[-1]); r = np.arange(p.shape[0])
    return np.where(inside, p[r, idx] / w[idx], 0.0)
def gap(e, dens, a, c, w1, w2, mask):
    p = bin_probs(e, c)
    num = dens(p, e, a - 1.0); den = dens(p, e, a)
    rn = np.where(den > 0, num / np.where(den > 0, den, 1), 0)
    rt = law.r0(a, w1, w2)
    return float(np.sqrt(np.mean(((rn - rt)[mask]) ** 2)) / SD0)
for n in (2000, 20000):
    for d in range(3):
        f = law.draw(n, 777 * n + d)
        w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
        c = law.c_of(w1, w2)
        k = default_density_bins(n)
        mask = np.ones(n, bool); mask[0] = False
        clean = gap(grids.hybrid_edges(a, k), mm.mm_density, a, c, w1, w2, mask)
        b = a.copy(); b[0] = c[0] + 25.0   # one extreme dose (~17 SD), excluded from the error
        out = gap(grids.hybrid_edges(b, k), mm.mm_density, b, c, w1, w2, mask)
        shipped = gap(bin_edges(a, k), step, a, c, w1, w2, mask)
        print(json.dumps(dict(n=n, draw=d, chosen_clean=round(clean, 4), chosen_one_outlier=round(out, 4), shipped_clean=round(shipped, 4))))
