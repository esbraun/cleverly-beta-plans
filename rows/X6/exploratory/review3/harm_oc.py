"""Operating characteristic of rev 3's harm clause (SE-ratio half) and of the benefit clause under a
blanket inflation of the IC SE, one base-like cell, R = 3,600 (normal approximations as rev3_sizing)."""
import numpy as np
from scipy.stats import norm
R, z = 3600, norm.ppf(0.995)
print("harm clause, P(99% SE-ratio interval above 1.07) at true ratio r:")
for r in (1.05, 1.07, 1.08, 1.09, 1.10, 1.11, 1.12, 1.14):
    sd = r / np.sqrt(2 * (R - 1))
    print(f"  r {r:.2f}: {1 - norm.cdf((1.07 + z * sd - r) / sd):.3f}")
# benefit clause under S' = c * IC (no PV information): coverage of a Wald interval whose SE is c times
# an SE with ratio rho and coverage cov0; treated cause 2 (IC ratio 0.924, pooled coverage 0.898).
cov0 = 0.898
q0 = norm.ppf((1 + cov0) / 2)  # effective half-width multiplier reproducing IC's coverage
for c in (1.01, 1.02, 1.03, 1.05):
    cov = 2 * norm.cdf(c * q0) - 1
    gain = cov - cov0
    se = np.sqrt(gain / R)
    p = 1 - norm.cdf((z * se - gain) / se)
    print(f"blanket IC x {c:.2f}: coverage {cov:.3f}, gain {gain:.4f}, P(benefit clause passes at this row) {p:.3f}")
