"""P-qg's direct simulation on the real laws (entry check preview)."""
import os
import sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ext
from ext import L, band_readings, EquivalenceBands
warnings.simplefilter("ignore")
law, R = sys.argv[1], int(sys.argv[2])
truth = L.truth(law, slope=0.5)
psi, se = [], []
for r in range(R):
    d = L.direct_row(law, "P-qg", 1000, 7_000_000 + r, slope=0.5)
    psi.append(d["psi"]); se.append(d["se"])
b, q, c = band_readings(np.array(psi), np.array(se), truth, EquivalenceBands())
print(law, R, [(x.name, round(x.estimate, 3), round(x.lower, 3), round(x.upper, 3)) for x in (b, q, c)], flush=True)
