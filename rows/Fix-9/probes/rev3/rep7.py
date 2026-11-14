"""Rev 3 grid choice: rev 2 gap rule (grids3) against the relative gap rule (grids4), exact masses
through the package's hazard clip, rev 3 reading.  argv: law n draws.  Same draws as rep4-rep6."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids3, grids4, rread, recon, pkgmass
from cleverly.learners.density import default_density_bins
TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law, n, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bound = TR[law][1]; K = default_density_bins(n)
for d in range(draws):
    f = laws.draw(law, n, 5150 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    c = laws.c_of(w1, w2); rt = laws.r0(law, a, w1, w2)
    row = dict(law=law, n=n, draw=d)
    for g, fn in (("v3", grids3.gap_edges), ("v4", grids4.gap_edges)):
        e = fn(a, K); occ = np.histogram(a, e)[0] > 0
        cnt = np.histogram(a, e)[0]
        pp = pkgmass.through_package(laws.bin_probs(law, e, c))
        rn = laws.ratio_from(law, lambda v: rread.rpoly(pp, e, v, occ), a)
        row[g] = round(float(np.sqrt(np.mean((rn - rt) ** 2)) / bound), 5)
        row["B_" + g] = int(e.size - 1); row["thin_" + g] = int(np.sum((cnt > 0) & (cnt < 5)))
        if g == "v3":
            rh = laws.ratio_from(law, lambda v: recon.step(pp, e, v), a)
    print(json.dumps(row), flush=True)
