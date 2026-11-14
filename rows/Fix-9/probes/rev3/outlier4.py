"""Reading: rev 3 reading (rread.rpoly, floor 1e-10); rev 3 grid (grids4, relative gap rule); same draws as the rev 2 version.
Reviewer's finding-1 case on the final design: law G with row 0 moved 25 above its centre.
Exact masses; gap over all other rows.  argv: n draws"""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids, grids3, grids4, recon, mm
import rread
from cleverly.learners.density import bin_edges, default_density_bins
n, draws = int(sys.argv[1]), int(sys.argv[2])
bound = 2.1802671430413594
K = default_density_bins(n)
for d in range(draws):
    f = laws.draw("G", n, 777 * n + d)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    c = laws.c_of(w1, w2)
    mask = np.ones(n, bool); mask[0] = False
    row = dict(n=n, draw=d)
    q99 = np.quantile(a, 0.99); top = a.max()
    for tag, x in (("clean", a), ("extreme", np.where(np.arange(n) == 0, c + 25.0, a))):
        rt = laws.r0("G", x, w1, w2)
        for name, grid, rd in (("rev1", lambda z: grids.hybrid_edges(z, K), lambda p, e, v, o: mm.mm_density(p, e, v)),
                               ("rev3", lambda z: grids4.gap_edges(z, K), lambda p, e, v, o: rread.rpoly(p, e, v, o)),
                               ("shipped", lambda z: bin_edges(z, K), lambda p, e, v, o: recon.step(p, e, v))):
            e = grid(x); occ = np.histogram(x, e)[0] > 0
            p = laws.bin_probs("G", e, c)
            rn = laws.ratio_from("G", lambda v: rd(p, e, v, occ), x)
            row[f"{name}_{tag}_B99"] = int(np.sum((e[:-1] >= q99) & (e[:-1] < top)))
            row[f"{name}_{tag}"] = round(float(np.sqrt(np.mean(((rn - rt)[mask]) ** 2)) / bound), 4)
    print(json.dumps(row), flush=True)
