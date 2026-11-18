"""Exact-mass comparison, rev 2 polygon readings (same draws as rep4.py).  argv: law n draws"""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids, grids3, recon, mm
from cleverly.learners.density import bin_edges, default_density_bins

TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law, n, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bound = TR[law][1]
K = default_density_bins(n)
GRIDS = {
    "equal": lambda a: bin_edges(a, K),
    "v1": lambda a: grids.hybrid_edges(a, K, 20, 1.0),
    "v3": lambda a: grids3.gap_edges(a, K, 20, 1.0),
    "v3w2": lambda a: grids3.gap_edges(a, K, 20, 2.0),
    "v3f40": lambda a: grids3.gap_edges(a, K, 40, 1.0),
}
READ = {
    "step": lambda p, e, v, o: recon.step(p, e, v),
    "mm1": lambda p, e, v, o: mm.mm_density(p, e, v),
    "v4": lambda p, e, v, o: recon.v4(p, e, v, o),
    "v4mc": lambda p, e, v, o: recon.v4(p, e, v, o, limiter="mc"),
    "v4central": lambda p, e, v, o: recon.v4(p, e, v, o, limiter="central"),
    "lfp": lambda p, e, v, o: recon.lfp(p, e, v),
    "cpoly": lambda p, e, v, o: recon.cpoly(p, e, v, o),
    "slfp": lambda p, e, v, o: recon.slfp(p, e, v, o, "outer"),
}
PAIRS = [("v3", "cpoly"), ("v3", "slfp"), ("equal", "cpoly"), ("v3w2", "cpoly"), ("v3f40", "cpoly")]
for d in range(draws):
    f = laws.draw(law, n, 5150 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    c = laws.c_of(w1, w2)
    rt = laws.r0(law, a, w1, w2)
    row = dict(law=law, n=n, draw=d)
    cache = {}
    for g, r in PAIRS:
        if g not in cache:
            e = GRIDS[g](a)
            occ = np.histogram(a, e)[0] > 0
            cache[g] = (e, laws.bin_probs(law, e, c), occ)
            row["B_" + g] = int(e.size - 1)
        e, p, occ = cache[g]
        rn = laws.ratio_from(law, lambda v: READ[r](p, e, v, occ), a)
        row[g + "|" + r] = round(float(np.sqrt(np.mean((rn - rt) ** 2)) / bound), 5)
    print(json.dumps(row), flush=True)
