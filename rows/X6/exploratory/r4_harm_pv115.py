"""Rev 4: firing probability of rev 3's harm clause under the near-band mutation PV x 1.15, one
base-like cell, R = 3,600, the normal approximation of review3/harm_oc.py.  The mutated S ratio at
each first-quartile row is the predicted S ratio (rev3_sizing.out) times sqrt(1.15), since S takes
PV in 93% to 100% of first-quartile draws (2.1.6); the clause fires when any row's 99% SE-ratio
interval lies above 1.07."""
import numpy as np
from scipy.stats import norm
R, z = 3600, norm.ppf(0.995)
pred = np.array([1.031, 1.001, 0.993, 1.037, 0.999, 1.018])
for mult in (1.0, 1.15):
    r = pred * np.sqrt(mult)
    sd = r / np.sqrt(2 * (R - 1))
    p = 1 - norm.cdf((1.07 + z * sd - r) / sd)
    print(f"PV x {mult}: ratios {np.round(r, 3)}, per-row fire {np.round(p, 3)}, cell fires {1 - np.prod(1 - p):.3f}")
