import sys, itertools
import numpy as np
from cleverly.learners import density as new
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_pilot as pilot
sys.path.insert(0, "/tmp/claude-0/-home-user/57f9befc-800a-5908-bb6c-e39c6dfb5d8b/scratchpad")
import mutdiff_fixed as mf
for r in range(3000):
    a = law.draw("C", 20_000, pilot.seed("ic_gap_tail_C_n20000", r))["A"].to_numpy(); b = new.default_density_bins(a.size)
    e1 = new.bin_edges(a, b); c1 = np.histogram(a, e1)[0]
    new._refine = mf.FIXED; e2 = new.bin_edges(a, b); new._refine = mf.shipped_refine
    one = np.where(c1[1:-1] == 1)[0] + 1
    fp = not (e2.shape == e1.shape and np.array_equal(e2, e1))
    if one.size or fp:
        for i in one:
            print(r, "1-row bin", np.round(e1[i-2:i+3], 3).tolist(), c1[i-2:i+2].tolist())
        if fp:
            d = sorted(set(np.round(e1, 4)) ^ set(np.round(e2, 4)))
            print(r, "fixed-point diff edges", d, "shipped counts near", np.histogram(a, e1)[0][-6:].tolist(), "fixed", np.histogram(a, e2)[0][-6:].tolist())
