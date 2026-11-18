import importlib.util, sys
import numpy as np
from cleverly.learners import density as new
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_pilot as pilot
S = "/tmp/claude-0/-home-user/57f9befc-800a-5908-bb6c-e39c6dfb5d8b/scratchpad"
spec = importlib.util.spec_from_file_location("cleverly.learners._old", f"{S}/old/src/cleverly/learners/density.py")
old = importlib.util.module_from_spec(spec); old.__package__ = "cleverly.learners"; sys.modules[spec.name] = old; spec.loader.exec_module(old)
sys.path.insert(0, S)
import mutdiff_fixed as mf
label = "ic_gap_tail_C_n20000"; changed = []; fp_diff = 0; one_row_old = one_row_new = 0
for r in range(3000):
    a = law.draw("C", 20_000, pilot.seed(label, r))["A"].to_numpy(); b = new.default_density_bins(a.size)
    e0, e1 = old.bin_edges(a, b), new.bin_edges(a, b)
    c0, c1 = np.histogram(a, e0)[0], np.histogram(a, e1)[0]
    one_row_old += int(np.any(c0[1:-1] == 1)); one_row_new += int(np.any(c1[1:-1] == 1))
    if e0.shape != e1.shape or not np.array_equal(e0, e1):
        changed.append(r)
    new._refine = mf.FIXED
    try:
        e2 = new.bin_edges(a, b)
    finally:
        new._refine = mf.shipped_refine
    fp_diff += int(e2.shape != e1.shape or not np.array_equal(e2, e1))
print("changed", len(changed), changed[:10], "fixed-point differs", fp_diff, "draws with an interior 1-row bin: old", one_row_old, "new", one_row_new)
