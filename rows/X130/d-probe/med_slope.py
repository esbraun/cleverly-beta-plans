"""Part D probe: does the shipped calibration slope of h (nuisance_models) flag h2 on law S?

Run from a cleverly-tmle checkout of origin/main:  PYTHONPATH=src python med_slope.py N
A flag is |slope - 1| / SE above the two-sided Bonferroni z over the fit's tested reports.
"""
import sys, warnings, json
warnings.simplefilter("ignore")
sys.path.insert(0, ".")
import numpy as np
from scipy.stats import norm
from tests.studies import _mediation_static_law as ml
L = ml.LAWS["S"]; n = 2000
rows = {"truth": [], "h2": []}
for i in range(int(sys.argv[1])):
    frame = L.draw(n, 9_100_000 + i)
    for cell in rows:
        d = ml.fit(L, frame, cell, seed=i).diagnostics.nuisance_models()
        tested = [m for m in d.models if np.isfinite(m.metrics.get("calibration_slope_se", np.nan))]
        z = norm.ppf(1 - 0.025 / len(tested))
        h = [m for m in tested if m.name == "mediated_treatment"][0].metrics
        rows[cell].append((h["calibration_slope"], abs(h["calibration_slope"] - 1) / h["calibration_slope_se"] > z))
print(json.dumps({c: {"h_slope_flags": int(sum(f for _, f in v)), "mean_h_slope": round(float(np.mean([s for s, _ in v])), 3), "sets": len(v)} for c, v in rows.items()}))
