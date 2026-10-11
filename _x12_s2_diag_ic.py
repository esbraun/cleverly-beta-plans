"""S2 diagnosis: fitted IC vs closed-form EIF row by row. Not committed."""
import sys, warnings
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
from tests.studies import longitudinal_mtp_common as c, longitudinal_mtp_properties as p
n = int(sys.argv[1])
f = c.sample_continuous(n, 777)
r = p.continuous_fit(f, "both_correct")
ic = np.asarray(r.influence_curves[p.UP], dtype=float)
eif = c.continuous_eif("up", f) - c.continuous_eif("natural", f)
print("sd ic", ic.std(), "sd eif", eif.std(), "bound", p.EFFICIENCY_SD["up"], "corr", np.corrcoef(ic, eif)[0, 1])
d = ic - eif
print("sd diff", d.std())
fit = r.fits["up"]
rt1 = c._node_ratio("up", 1, f["A1"].to_numpy(), c.mean1(f["W"].to_numpy()), np.zeros(n))
rt2 = c._node_ratio("up", 2, f["A2"].to_numpy(), c.mean2(f["W"].to_numpy(), f["A1"].to_numpy(), f["L2"].to_numpy()), f["A1"].to_numpy())
rb = np.asarray(fit.node_ratio, dtype=float)
print("node1 ratio mean/sd fitted", rb[:, 0].mean(), rb[:, 0].std(), "true", rt1.mean(), rt1.std(), "maxabs", np.max(np.abs(rb[:, 0] - rt1)))
print("node2 ratio mean/sd fitted", rb[:, 1].mean(), rb[:, 1].std(), "true", rt2.mean(), rt2.std(), "maxabs", np.max(np.abs(rb[:, 1] - rt2)))
