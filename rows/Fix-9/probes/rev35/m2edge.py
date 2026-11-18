import sys, numpy as np, m2patch
import cleverly.learners.density as dm
from tests import mtp_density_tails_law as law
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
L, n, stream = sys.argv[1], int(sys.argv[2]), sys.argv[3]
shipped = dm._refine; m2patch.THIN = 3.0
for d in map(int, sys.argv[4:]):
    a = law.columns(law.draw(L, n, stream_seed(study.STUDY, stream, L, n, d)))[2]
    k = dm.default_density_bins(a.size)
    e1 = dm.bin_edges(a, k)
    dm._refine = m2patch._refine
    try: e2 = dm.bin_edges(a, k)
    finally: dm._refine = shipped
    s1, s2 = set(np.round(e1, 4)), set(np.round(e2, 4))
    c1, c2 = np.histogram(a, e1)[0], np.histogram(a, e2)[0]
    print(d, "median %.2f" % np.median(a), "only shipped", sorted(s1 - s2), "only thin3", sorted(s2 - s1))
    for e, c, nm in ((e1, c1, "shipped"), (e2, c2, "thin3")):
        idx = [i for i in range(len(c)) if round(e[i], 4) in (s1 ^ s2) or round(e[i + 1], 4) in (s1 ^ s2)]
        print("  ", nm, [(round(e[i], 3), round(e[i + 1], 3), int(c[i])) for i in idx])
