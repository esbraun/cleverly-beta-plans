"""Planning pass probabilities for the X81 calibration, bias and control cells (normal approximation)."""
import numpy as np
from scipy.stats import norm
Z = norm.ppf(0.995)
def se_ratio_pass(R, ratio=1.0, se_cv=0.0, band=(0.93, 1.07)):
    # SE ratio = mean(se)/sd(est); sd of its estimate ~ ratio*sqrt(1/(2R) + se_cv^2/R)
    s = ratio * np.sqrt(1 / (2 * R) + se_cv**2 / R)
    lo, hi = band
    # pass when hat - Z s > lo and hat + Z s < hi, hat ~ N(ratio, s)
    return max(0.0, norm.cdf((hi - Z * s - ratio) / s) - norm.cdf((lo + Z * s - ratio) / s))
def bias_pass(R, b=0.0, margin=0.25):
    s = 1 / np.sqrt(R)
    return max(0.0, norm.cdf((margin - Z * s - b) / s) - norm.cdf((-margin + Z * s - b) / s))
def control_fail_power(R, b, margin=0.25):
    # the control fails when its 99% interval leaves the equivalence margin entirely on one side
    s = 1 / np.sqrt(R)
    return norm.cdf((abs(b) - margin - Z * s) / s)
print("calibration, per cell at SE ratio 1 (se_cv 0.05) and family of k independent cells:")
for R in (1600, 2000, 2400, 2800, 3200, 3600):
    p = se_ratio_pass(R, se_cv=0.05)
    print(f"  R={R}: cell {p:.4f}; family10 {p**10:.3f}; family20 {p**20:.3f}")
print("calibration at the committed single-split readings (ratio 1.024, worst known_arms cell), R=3200:",
      round(se_ratio_pass(3200, 1.024, 0.05), 3))
print("bias rows at b=0:", {R: round(bias_pass(R), 4) for R in (400, 800)})
print("bias rows at b=0.05:", {R: round(bias_pass(R, 0.05), 4) for R in (400, 800)})
print("VL1 level-set-breaking control (committed b=-0.69) power:", {R: round(control_fail_power(R, -0.69), 4) for R in (400, 800)})
print("rm_d untargeted control (committed b=-1.24) power:", {R: round(control_fail_power(R, -1.24), 4) for R in (400, 800)})
