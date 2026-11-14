"""IC and S pass probabilities at R = 14,400 at observed coverages (first quartile, base law)."""
import sys
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies.evidence.registry import Margins
from tests.studies.repeated_sizing import calibration_pass
m = Margins()
R = 14400
rows = {  # name: (IC ratio registered, IC cov registered, IC cov b1 1037, IC cov 600, S ratio pred, S cov b1 (c_max, switched ~all), S cov 600)
    "treated c1": (0.998, 0.945, 0.959, 0.948, 1.031, 0.968, 0.962),
    "treated c2": (0.924, 0.881, 0.889, 0.913, 1.001, 0.920, 0.938),
    "control c1": (0.962, 0.919, 0.927, 0.933, 0.993, 0.942, 0.955),
    "control c2": (1.005, 0.945, 0.945, 0.952, 1.037, 0.950, 0.957),
    "rd c1":      (0.976, 0.931, 0.927, 0.937, 1.000, 0.933, 0.952),
    "rd c2":      (0.965, 0.924, 0.908, 0.918, 1.018, 0.925, 0.940),
}
print(f"{'row':11s} IC@reg  IC@b1  IC@600 | S@b1   S@600  S@pooled")
for k, (ri, c_reg, c_b1, c_600, rs, s_b1, s_600) in rows.items():
    f = lambda r, c: float(calibration_pass(m, R, np.array([r]), coverage=c)[0])
    pooled = (1037 * s_b1 + 600 * s_600) / 1637
    print(f"{k:11s} {f(ri, c_reg):.3f}  {f(ri, c_b1):.3f}  {f(ri, c_600):.3f} | {f(rs, s_b1):.3f}  {f(rs, s_600):.3f}  {f(rs, pooled):.3f} (cov {pooled:.3f})")
