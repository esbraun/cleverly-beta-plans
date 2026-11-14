import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-9/probes/rev3")
import lawsb, rread, grids4
from cleverly.learners.density import default_density_bins
for law in ("U", "B"):
    n = 2000
    f = lawsb.draw(law, n, 7700 * n + 0 + (0 if law == "B" else 50000))
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    e = grids4.gap_edges(a, default_density_bins(n), 20, 1.0)
    occ = np.histogram(a, e)[0] > 0
    p = lawsb.bin_probs(law, e, w1, w2, package=True)
    u = lawsb.upper(law, w1, w2)
    K = rread.knots(p, e, occ, np.zeros(n), u)
    tot = rread.bin_masses(K).sum(axis=1)
    # also a dense quadrature of the evaluated density on [0, u_i] for 50 rows
    rows = np.arange(50); errs = []
    for i in rows:
        x = np.linspace(e[0], e[-1], 200001); 
        Ki = rread.knots(p[i:i+1].repeat(x.size, 0)[:1], e, occ, np.zeros(1), u[i:i+1])
        g = rread.evaluate({k: (v.repeat(x.size, 0) if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in Ki.items()}, e, x)
        errs.append(abs(np.trapezoid(g, x) - 1))
    print(law, "max |sum bin masses - 1| %.2e" % np.max(np.abs(tot - 1)), "max |trapezoid - 1| over 50 rows %.2e" % max(errs), "passes", K["passes"])
