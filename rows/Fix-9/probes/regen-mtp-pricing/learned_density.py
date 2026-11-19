"""Learned-density calibration cells: what moved between main and the regen (4956146b)."""
import numpy as np, pandas as pd
from scipy.stats import norm
m = pd.read_csv("main/properties.csv"); r = pd.read_csv("regen/properties.csv")
c = ["cell","replicates","bias","empirical_se","mean_std_error","se_ratio","se_ratio_ci_lower","se_ratio_ci_upper","coverage","coverage_ci_lower","coverage_ci_upper","passed"]
sel = lambda d: d[(d.property=="interval_calibration") & d.cell.str.contains("learned_density") & d.cell.str.endswith("correctly_specified")][c]
pd.set_option("display.width", 250)
j = sel(m).merge(sel(r), on="cell", suffixes=("_main","_regen")).set_index("cell").T
print(j.to_string())
# Size: the SE-ratio band is (0.93, 1.07); the interval half-width at R = 2,000 is about 0.045.
# Probability that the whole 99% interval lies inside the band, for a true ratio rho,
# with the regen's relative half-width h (normal approximation on log scale).
print("\nP(SE-ratio interval inside (0.93, 1.07)) at R = 2,000 given true ratio rho:")
for cell, row in sel(r).set_index("cell").iterrows():
    h = (np.log(row.se_ratio_ci_upper) - np.log(row.se_ratio_ci_lower)) / 2
    s = h / norm.ppf(0.995)
    out = []
    for rho in (1.00, 1.01, 1.02, 1.03, 1.04):
        lo, hi = np.log(0.93) + h, np.log(1.07) - h
        out.append(f"rho {rho:.2f}: {norm.cdf((hi-np.log(rho))/s)-norm.cdf((lo-np.log(rho))/s):.3f}")
    print(f"  {cell}: half-width {h:.4f} (log); " + ", ".join(out))
