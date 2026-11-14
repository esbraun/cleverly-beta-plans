"""End rule on exact masses through the package clip, rev 3 grid: second against nearest secant.
argv: law n draws.  Same draws as rep7."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids4, rread, pkgmass
from cleverly.learners.density import default_density_bins
TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law, n = sys.argv[1], int(sys.argv[2])
_d = sys.argv[3].split(":")
DR = range(int(_d[0]), int(_d[1])) if len(_d) == 2 else range(int(_d[0]))
bound = TR[law][1]; K = default_density_bins(n)
for d in DR:
    f = laws.draw(law, n, 5150 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    c = laws.c_of(w1, w2); rt = laws.r0(law, a, w1, w2)
    e = grids4.gap_edges(a, K); occ = np.histogram(a, e)[0] > 0
    pp = pkgmass.through_package(laws.bin_probs(law, e, c))
    row = dict(law=law, n=n, draw=d)
    for end in ("second", "nearest"):
        rn = laws.ratio_from(law, lambda v: rread.rpoly(pp, e, v, occ, end=end), a)
        row[end] = round(float(np.sqrt(np.mean((rn - rt) ** 2)) / bound), 5)
    print(json.dumps(row), flush=True)
