import numpy as np, sys
sys.path.insert(0, "/tmp/claude-0/fix9-review")
import grids
from cleverly.learners.density import bin_edges, default_density_bins
def summ(tag, a, k):
    e = grids.hybrid_edges(a, k, 20, 1.0)
    cnt = np.histogram(a, e)[0]
    w = np.diff(e)
    print(f"{tag}: n={a.size} K={k} B={e.size-1} min_count={cnt.min()} n_lt20={np.sum(cnt<20)} top_w={w[-1]:.3g} bottom_w={w[0]:.3g} max_core_w={w.max():.3g}")
    return e
rng = np.random.default_rng(1)
a = 1 + 1.5*rng.standard_normal(2000)
summ("G 2000 default", a, default_density_bins(2000))
summ("G 2000 oracleK", a, 320)
a2 = 1 + 1.5*rng.standard_normal(20000)
summ("G 20000 default", a2, default_density_bins(20000))
summ("G 20000 oracleK", a2, 1486)
summ("G 200 K20", a[:200], 20)
# outlier
b = a2.copy(); b[0] = 40.0
e0 = summ("G 20000 default (no outlier)", a2, default_density_bins(20000))
e1 = summ("G 20000 default + one dose at 40", b, default_density_bins(20000))
# number of bins above q99 with and without
for tag, e, x in (("clean", e0, a2), ("outlier", e1, b)):
    q = np.quantile(x, 0.99); print(tag, "bins above q99:", np.sum(e[:-1] > q), "widest bin below max nonoutlier:", np.diff(e[e < a2.max()+1e-6]).max().round(3))
# lognormal dose
c = np.exp(rng.standard_normal(20000))
summ("lognormal 20000", c, default_density_bins(20000))
summ("lognormal 20000 equal-mass", c, default_density_bins(20000))
eq = bin_edges(c, default_density_bins(20000)); print("eqmass top width", np.diff(eq)[-1].round(2), "bottom", np.diff(eq)[0].round(4))
# discrete doses
d = rng.choice([0., 1., 2., 5.], 2000)
try:
    summ("discrete 4 doses K=4", d, 4)
except Exception as ex: print("discrete", type(ex).__name__, ex)
