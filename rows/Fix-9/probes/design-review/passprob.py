"""Recompute the declared pass probabilities of mtp-density-tails from their stated inputs."""
import math
import numpy as np
from scipy.stats import norm, betabinom, beta, binom

Z = norm.ppf(0.995)
arm = lambda R: 2 * norm.cdf(0.07 * math.sqrt(2 * R) - Z) - 1
print(f"arm at 3,200: {arm(3200):.4f}; ten arms: {arm(3200)**10:.4f}")
c_pass = 1 - betabinom.cdf(25, 30, 20.5, 0.5)
gt_pass = betabinom.cdf(6, 220, 0.5, 80.5)
print(f"cluster C (>=26/30 | 20/20): {c_pass:.4f}; GT (<=6/220 | 0/80): {gt_pass:.4f}; product {c_pass*gt_pass:.4f}")
gap_pred = {"G": 0.980, "T": 0.936, "C": 0.999, "B": 0.987, "U": 0.996}
gap_plug = {"G": 0.998, "T": 0.982, "C": 1.0, "B": 0.999, "U": 0.9999}
pp = np.prod(list(gap_pred.values())); pl = np.prod(list(gap_plug.values()))
print(f"ic_gap family: predictive {pp:.4f}, plug-in {pl:.4f}")
print(f"whole study (independent): predictive {arm(3200)**10*pp*c_pass*gt_pass:.4f}, plug-in {arm(3200)**10*pl*c_pass*gt_pass:.4f}")
# What the declared design-test gates admit at their floors.
print(f"floor admitted by the design-test gates: calibration plug-in 0.90 each -> {0.9**10:.3f}; "
      f"ic_gap family 0.85; cluster 0.90 x 0.90 -> {0.85*0.81*0.9**10:.3f} whole")
# Pilot: if the 220 G/T pilot draws warn on none, the GT clause's predictive pass.
for k, m in ((0, 220), (0, 300), (1, 300)):
    print(f"GT clause from a pilot of {k}/{m}: {betabinom.cdf(6, 220, k+.5, m-k+.5):.4f}")
for k in (30, 29, 28):
    print(f"C clause from a pilot of {k}/30 (+ probe 20/20 pooled {k+20}/50): {1-betabinom.cdf(25,30,k+.5,30-k+.5):.4f} ({1-betabinom.cdf(25,30,k+20.5,50-k-20+.5):.4f})")
# Calibration extension trigger: pilot SE ratio at which the plug-in falls to 0.90 at R=3,200.
def plug(r, R=3200):
    sd = r / math.sqrt(2 * R)
    return max(norm.cdf((1.07 - r) / sd - Z) - norm.cdf((0.93 - r) / sd + Z), 0)
lo = next(r for r in np.arange(0.93, 1.0, 1e-4) if plug(r) >= 0.90)
hi = next(r for r in np.arange(1.07, 1.0, -1e-4) if plug(r) >= 0.90)
print(f"plug-in >= 0.90 for pilot ratio in [{lo:.4f}, {hi:.4f}]")
for d in (400, 800):
    sd = 1 / math.sqrt(2 * d)
    p_in = norm.cdf((hi - 1) / sd) - norm.cdf((lo - 1) / sd)
    print(f"  calibrated arm, {d}-draw pilot: P(no extension) {p_in:.3f}; ten arms all clear {p_in**10:.3f}; expected extensions {10*(1-p_in):.2f}")
# DR controls: coverage and power at bias b (in own SEs), R = 1,000.
def power(cov, R=1000):
    counts = np.arange(R + 1)
    upper = np.where(counts == R, 1.0, beta.ppf(0.995, counts + 1, R - counts))
    return binom.pmf(counts, R, cov)[upper < 0.92].sum()
for label, b in (("both-wrong G (one-step, impl.)", 1.83), ("both-wrong T (one-step, impl.)", 1.69),
                 ("pre-fix G (impl.)", 1.3), ("plan both-wrong G", 2.18), ("plan pre-fix G", 2.1)):
    cov = norm.cdf(1.96 - b) - norm.cdf(-1.96 - b)
    print(f"{label}: bias {b} SE -> coverage {cov:.3f}, power at R=1,000 {power(cov):.6f}")
b_min = next(b for b in np.arange(0.3, 2, 0.005) if power(norm.cdf(1.96 - b) - norm.cdf(-1.96 - b)) >= 0.999)
print(f"smallest bias with power >= 0.999 at R=1,000: {b_min:.3f} SE")
