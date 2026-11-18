"""Reading: rev 3 reading (rread.rpoly, floor 1e-10); rev 3 grid (grids4, relative gap rule); same draws as the rev 2 version.
W2 tail-weight witness on the final design: exact masses, five seeds; laws G, C, S.
Median over seeds of r_n/r0 at the largest main-component dose, and the median of r_n/r0 over the
top 1% of doses (main component)."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids3, grids4, recon
import rread
from cleverly.learners.density import bin_edges, default_density_bins
C = {
    "shipped": (lambda a, K: bin_edges(a, K), lambda p, e, v, o: recon.step(p, e, v)),
    "reading_only": (lambda a, K: bin_edges(a, K), lambda p, e, v, o: rread.rpoly(p, e, v, o)),
    "grid_only": (lambda a, K: grids4.gap_edges(a, K), lambda p, e, v, o: recon.step(p, e, v)),
    "rev3": (lambda a, K: grids4.gap_edges(a, K), lambda p, e, v, o: rread.rpoly(p, e, v, o)),
}
for law in ("G", "C", "S"):
    for n in (2000, 20000):
        K = default_density_bins(n)
        for d in range(5):
            f = laws.draw(law, n, 1000 * n + d)
            w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
            c = laws.c_of(w1, w2); rt = laws.r0(law, a, w1, w2)
            main = a < 12 if law == "C" else np.ones(n, bool)
            am = np.where(main, a, -np.inf)
            top = np.argsort(am)[-max(n // 100, 1):]; mx = int(np.argmax(am))
            row = dict(law=law, n=n, draw=d)
            for k, (g, rd) in C.items():
                e = g(a, K); occ = np.histogram(a, e)[0] > 0; p = laws.bin_probs(law, e, c)
                rn = laws.ratio_from(law, lambda v: rd(p, e, v, occ), a)
                row[k] = [round(float(np.median(rn[top] / rt[top])), 3), round(float(rn[mx] / rt[mx]), 3), round(float(rn[mx]), 2)]
            print(json.dumps(row), flush=True)
