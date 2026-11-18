"""M2: how much of the max row's error is the open outer tail? Law G at 20,000 and 2,000, exact
masses: r_n/r0 at the max (and min) with the bin masses as fitted (outer bins open), and with the
outer bins closed at the sample extremes (mass beyond moved... removed and the row renormalised)."""
import numpy as np, sys
from tests import mtp_density_tails_law as law
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
import cleverly.learners.density as dm
n, draws = int(sys.argv[1]), int(sys.argv[2])
res = {"open": [], "closed": [], "iso": []}
for d in range(draws):
    f = law.draw("G", n, stream_seed(study.STUDY, "rev35_opentail", n, d))
    w1, w2, a, y = law.columns(f)
    e = dm.bin_edges(a, dm.default_density_bins(a.size)); occ = dm.bin_occupancy(a, e)
    i = int(np.argmax(a))
    W1, W2 = w1[i:i+1], w2[i:i+1]
    p = law.bin_probabilities("G", e, W1, W2)
    full = law.cdf("G", e[None, :], W1[:, None], W2[:, None]); pc = np.diff(full, axis=1); pc = pc / pc.sum()
    x = np.array([[a[i] - 1.0, a[i]]]); tr = law.pdf("G", x[0], np.repeat(W1, 2), np.repeat(W2, 2)); r0 = tr[0] / tr[1]
    for key, pp in (("open", p), ("closed", pc)):
        rd = dm._read(dm._knots(pp, e, occ), x)[0]
        res[key].append(rd[0] / rd[1] / r0)
    res["iso"].append(np.sum(a >= e[-2]) < 20)
for k in ("open", "closed"):
    v = np.array(res[k]); iso = np.array(res["iso"])
    print(n, k, f"median r_n/r0 at max {np.median(v):.3f}; q10 {np.quantile(v,.1):.3f}; min {v.min():.3f}; non-isolated median {np.median(v[~iso]):.3f}; isolated {np.round(v[iso],3)}")
