import sys
import numpy as np
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/rem")
from rule2 import cal_pass
s_h2 = (0.01242350782059319, 1.0088815475776833, 2000)
cells = {
    "D-LTMLE static": (-0.015, 1.009, 3000, "Ds"), "D-LTMLE dynamic": (-0.020, 0.988, 3000, "Dd"),
    "D-SDR static": (-0.016, 1.007, 2600, "Ds"), "D-SDR dynamic": (-0.019, 0.985, 2600, "Dd"),
    "I x2": (0.103, 0.976, 600, "I2"), "I x0.5": (-0.091, 0.995, 600, "I5"),
    "S h2": (s_h2[0], s_h2[1], s_h2[2], "S"), "C static": (-0.012, 1.005, 1600, "C"),
    "M slope": (-0.018, 1.023, 2000, "M"),
}
for R in (4800, 6000):
    ps = {k: cal_pass(abs(b) + 1/np.sqrt(m), r, R) for k, (b, r, m, g) in cells.items()}
    eff = {}
    for k, (b, r, m, g) in cells.items():
        eff[g] = min(eff.get(g, 1.0), ps[k])
    print(R, {k: round(v, 5) for k, v in ps.items()}, "indep %.5f eff %.5f" % (np.prod(list(ps.values())), np.prod(list(eff.values()))))
# sensitivity: SE-ratio at pilot reading +/- 1 MC SE (relative 1/sqrt(2m))
for k in ("M slope", "I x2"):
    b, r, m, g = cells[k]
    se = r / np.sqrt(2 * (m - 1))
    for rr in (r - se, r, r + se, r + 2 * se):
        print(k, "true ratio %.4f" % rr, "pass@4800 %.3f" % cal_pass(abs(b) + 1/np.sqrt(m), rr, 4800), "pass@6000 %.3f" % cal_pass(abs(b) + 1/np.sqrt(m), rr, 6000))
