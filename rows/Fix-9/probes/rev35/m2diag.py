"""M2 diagnosis: law G, n = 20,000, the review's draw 11 and 12. Decompose the max row's ratio error
into the numerator g(a-1) and denominator g(a) readings, with exact bin masses."""
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
import cleverly.learners.density as dm
for d in (11, 12):
    f = law.draw("G", 20000, stream_seed(study.STUDY, "review_gappos", "G", 20000, d))
    w1, w2, a, y = law.columns(f)
    e = dm.bin_edges(a, dm.default_density_bins(a.size))
    occ = dm.bin_occupancy(a, e)
    i = int(np.argmax(a))
    p = law.bin_probabilities("G", e, w1[i:i+1], w2[i:i+1])
    k = dm._knots(p, e, occ)
    x = np.array([[a[i] - 1.0, a[i]]])
    rd = dm._read(k, x)[0]
    tr = law.pdf("G", x[0], np.repeat(w1[i], 2), np.repeat(w2[i], 2))
    b = np.searchsorted(e, x[0], side="right") - 1
    print(f"draw {d}: max A {a[i]:.3f}; bins of a-1, a: {b}, occupied {occ[b]}; edges {np.round(e[-5:],3)}")
    print(f"  g(a-1): read {rd[0]:.4e} true {tr[0]:.4e} ratio {rd[0]/tr[0]:.3f}; g(a): read {rd[1]:.4e} true {tr[1]:.4e} ratio {rd[1]/tr[1]:.3f}")
    print(f"  r_n {rd[0]/rd[1]:.3f} r0 {tr[0]/tr[1]:.3f}; second max {np.sort(a)[-2]:.3f}, D1 {a[i]-np.sort(a)[-2]:.3f}")
