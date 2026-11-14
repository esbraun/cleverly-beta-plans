import numpy as np, sys, json
sys.path.insert(0, "/tmp/claude-0/fix9-review")
import mm, law, grids
from outlier import gap
from cleverly.learners.density import default_density_bins
def phi(x):
    x = np.where(np.abs(x) < 1e-8, 1e-8, x); ax = np.abs(x) / 2
    return ax + np.log1p(-np.exp(-2 * ax)) - np.log(2 * ax)   # log(sinh(ax)/ax)
def slopes_corr(p, e, iters=4):
    w = np.diff(e); m = 0.5 * (e[:-1] + e[1:])
    with np.errstate(all="ignore"):
        ell = np.log(np.clip(p, 1e-300, None) / w[None, :])
    s = mm.slopes(p, e)
    for _ in range(iters):
        c = ell - phi(s * w[None, :])
        sec = np.diff(c, axis=1) / np.diff(m)[None, :]
        s = np.zeros_like(c); s[:, 1:-1] = mm.minmod(sec[:, :-1], sec[:, 1:])
        s[:, 0] = mm.minmod(sec[:, 0], sec[:, 1]); s[:, -1] = mm.minmod(sec[:, -1], sec[:, -2])
    return s
dc = lambda p, e, v: mm.mm_density(p, e, v, s=slopes_corr(p, e))
S = -1.3; e = np.array([0, .3, .5, 1.2, 1.4, 2.5, 2.7, 4.0]); F = lambda x: np.exp(S * x)
p = (F(e[:-1]) - F(e[1:])); p /= p.sum(); v = 0.5 * (e[1:-2] + e[2:-1]) + 0.1 * np.diff(e)[1:-1]
true = abs(S) * np.exp(S * v) / (F(e[0]) - F(e[-1]))
print("exponential, unequal widths, corrected secant: max rel err", float(np.max(np.abs(np.array([dc(p[None], e, np.array([x]))[0] for x in v]) / true - 1))))
for n in (2000, 8000, 32000):
    out = []
    for d in range(4):
        f = law.draw(n, 777 * n + d); w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A")); c = law.c_of(w1, w2)
        ed = grids.hybrid_edges(a, default_density_bins(n)); m = np.ones(n, bool)
        out.append((gap(ed, mm.mm_density, a, c, w1, w2, m), gap(ed, dc, a, c, w1, w2, m)))
    o = np.array(out); print(json.dumps(dict(n=n, minmod_median=round(float(np.median(o[:, 0])), 4), corrected_median=round(float(np.median(o[:, 1])), 4))))
