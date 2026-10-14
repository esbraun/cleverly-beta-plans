"""X46 rev 2: calibration family pass probability by replication count, at the pilot readings.

Cells and readings (median rows, rule3.log; S h2 read below).  D-LTMLE and D-SDR cells are
numerically the same estimator with cell means, so each pair counts once in the
'effective' product; the 'independent' product counts every cell.
"""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/rem")
from rule2 import cal_pass  # noqa: E402
import pilot  # noqa: E402

d = pd.concat([pd.read_csv(f, float_precision="round_trip") for f in ("pilot3_g01_S_8000.csv.gz", "pilot3_g01b_S_8000.csv.gz")])
p = d[d.name == "ate_regimen[always vs never @ t=2]"]
t = pilot.truth_of("S", "ate_regimen[always vs never @ t=2]")
sd = p.psi_med.std(ddof=1)
s_h2 = ((p.psi_med.mean() - t) / sd, p.se_med.mean() / sd, len(p))
print("S h2 RD at 8,000:", s_h2)
cells = {  # name: (bias, se_ratio, pilot samples, group)
    "D-LTMLE static": (-0.015, 1.009, 3000, "Ds"), "D-LTMLE dynamic": (-0.020, 0.988, 3000, "Dd"),
    "D-SDR static": (-0.016, 1.007, 2600, "Ds"), "D-SDR dynamic": (-0.019, 0.985, 2600, "Dd"),
    "I x2": (0.103, 0.976, 600, "I2"), "I x0.5": (-0.091, 0.995, 600, "I5"),
    "S h2": (s_h2[0], s_h2[1], s_h2[2], "S"), "C static": (-0.012, 1.005, 1600, "C"),
    "M slope": (-0.018, 1.023, 2000, "M"),
}
for R in (3600, 4800, 6000, 7200, 8000):
    ps = {k: cal_pass(abs(b) + 1 / np.sqrt(m), r, R) for k, (b, r, m, g) in cells.items()}
    eff = {}
    for k, (b, r, m, g) in cells.items():
        eff[g] = min(eff.get(g, 1.0), ps[k])
    print(R, " ".join(f"{k}={v:.3f}" for k, v in ps.items()),
          f"| independent {np.prod(list(ps.values())):.3f} effective {np.prod(list(eff.values())):.3f}")
