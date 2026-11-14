"""Blocker 1: covariate-dependent support with exact masses through the package's hazard clip.
argv: law n K seeds.  Readings: histogram, rev 2 (cpoly), rev 3 floor only, rev 3 floor + declared
support, and rev 2 on unclipped exact zeros with the review's row-wise break (reference)."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import lawsb, recon, rread, grids3, grids4
from cleverly.learners.density import default_density_bins
TR = json.load(open("/tmp/claude-0/fix9-plan/truthb.json"))
law, n = sys.argv[1], int(sys.argv[2])
K = default_density_bins(n) if sys.argv[3] == "default" else int(sys.argv[3])
seeds = range(int(sys.argv[4]))
psi0, bound = TR[law]
for sd in seeds:
    f = lawsb.draw(law, n, 7700 * n + sd + (0 if law == "B" else 50000))
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    e = grids4.gap_edges(a, K, 20, 1.0)
    occ = np.histogram(a, e)[0] > 0
    p = lawsb.bin_probs(law, e, w1, w2, package=True)
    u = lawsb.upper(law, w1, w2); lo = np.zeros(n)
    g0 = lawsb.pdf(law, a, w1, w2)
    rt = lawsb.r0(law, a, w1, w2)
    R = {
        "histogram": lambda v: recon.step(p, e, v),
        "rev2": lambda v: recon.cpoly(p, e, v, occ),
        "rev3_floor": lambda v: rread.rpoly(p, e, v, occ),
        "rev3_floor_support": lambda v: rread.rpoly(p, e, v, occ, lo, u),
        "rev3_floor_kappa7": lambda v: rread.rpoly(p, e, v, occ, kappa=np.log(1e3)),
    }
    row = dict(law=law, n=n, K=K, B=int(e.size - 1), seed=sd)
    for name, fn in R.items():
        g = fn(a)
        rat = g / g0
        rn = lawsb.ratio_from(law, fn, a, w1, w2)
        pos = rt > 0
        row[name] = dict(share_half=round(float(np.mean(rat < 0.5)), 4), min=float("%.3g" % rat.min()),
                         medlog=round(float(np.median(np.abs(np.log(np.maximum(rat, 1e-300))))), 5),
                         ratio_err=float("%.4g" % (np.sqrt(np.mean((rn - rt) ** 2)) / bound)),
                         max_over=float("%.3g" % np.max(rn[pos] / rt[pos])))
    print(json.dumps(row), flush=True)
