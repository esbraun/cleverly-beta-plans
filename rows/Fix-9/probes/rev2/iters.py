"""Exact masses, rev 2 grid: reading with 4 vs 50 fixed-point iterations (minmod and MC). argv: law n draws"""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids3, recon, mm
from cleverly.learners.density import default_density_bins
TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law, n, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); bound = TR[law][1]; K = default_density_bins(n)
for d in range(draws):
    f = laws.draw(law, n, 5150 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    c = laws.c_of(w1, w2); rt = laws.r0(law, a, w1, w2)
    e = grids3.gap_edges(a, K, 20, 1.0); occ = np.histogram(a, e)[0] > 0; p = laws.bin_probs(law, e, c)
    row = dict(law=law, n=n, draw=d)
    for lim in ("minmod", "mc"):
        for it in (4, 50):
            rd = lambda v, it=it, lim=lim: mm.mm_density(p, e, v, s=recon.segment_slopes(p, e, occ, iters=it, limiter=lim))
            rn = laws.ratio_from(law, rd, a)
            row[f"{lim}_{it}"] = round(float(np.sqrt(np.mean((rn - rt) ** 2)) / bound), 5)
    print(json.dumps(row), flush=True)
