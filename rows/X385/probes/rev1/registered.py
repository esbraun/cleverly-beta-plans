"""Ceiling shares on the registered flagged draws of the two repeated-outcome studies.
usage: registered.py sdr|ltmle FAMILY CONFIG"""
import sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
from ceiling import report
from tests.studies import ltmle_repeated_properties as l, sdr_repeated_properties as s

m = {"sdr": s, "ltmle": l}[sys.argv[1]]
spec = next(x for x in m.FIT_SETS if x[:2] == tuple(sys.argv[2:4]))
arm = "mechanism_correct" if spec[0] in ("correction_necessity", "targeting_necessity") else spec[1]
got = {}; flagged = total = 0
for (p,) in m._payloads((spec,)):
    f = m._draw(p); total += 1
    keep = (f.A1 == 1).to_numpy(); hit = False
    for t in (2, 3):
        a, y = f[f"A{t}"].to_numpy(), f[f"Y{t}"].to_numpy()
        keep = keep & (a == (f[f"Y{t-1}"] > 0)) & np.isfinite(y)
        hit |= any((keep & (a == j)).any() and np.ptp(y[keep & (a == j)]) == 0 for j in (0, 1))
    if not hit: continue
    flagged += 1
    for name, (sh, seen) in report(m.fit(f, arm)).items():
        if seen: got.setdefault(name, []).append((sh, min(z[1] for z in seen)))
print(sys.argv[1:], "draws", total, "flagged", flagged)
for k, v in got.items():
    x = np.array(v); print("  ", k, len(x), "units", x[:,1].min(), x[:,1].max(), "median share", np.median(x[:,0]).round(3), "<=.01", (x[:,0]<=.01).sum(), "<=.05", (x[:,0]<=.05).sum(), "<=.10", (x[:,0]<=.1).sum())
