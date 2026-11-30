"""Review 10: independent check of plan rev 8.2's exact refusal boundaries (5.1) and of the width
of a coverage interval at the floor. Usage: boundaries.py"""
import numpy as np
from scipy.stats import beta, binom, norm

Z = norm.ppf(0.995)
for R in (4000, 8000, 12000):
    k = np.arange(int(0.9 * R), int(0.96 * R))
    lo = beta.ppf(0.005, k, R - k + 1)
    hi = beta.ppf(0.995, k + 1, R - k)
    k0 = k[np.argmax(lo >= 0.92)]
    # coverage p at which P(run's lower end < 0.92) = 0.5
    ps = np.linspace(0.92, 0.94, 2001)
    p50 = ps[np.argmin(np.abs(binom.cdf(k0 - 1, R, ps) - 0.5))]
    i = np.argmax(lo >= 0.92) - 1
    print(f"R = {R:6,}: first k/R with CP lower >= 0.92: {k0 / R:.4f}; p with P(suspect) = 0.5: {p50:.4f}; "
          f"interval just below the floor: [{lo[i]:.4f}, {hi[i]:.4f}], width {hi[i] - lo[i]:.4f}; "
          f"upper SE bound 1.07 + z sqrt(0.572/R) = {1.07 + Z * np.sqrt(0.572 / R):.4f}; "
          f"lower 0.93 + ... = {0.93 + Z * np.sqrt(0.572 / R):.4f}")

# The conservative reading's designed chances (5.1 rule) at the R the IPSI rule can choose, one row
# at c = 0.572, SE leg only: calibrated = interval inside (0.93, 1.07); conservative = interval
# wholly above 1 with lower end <= 1.07 and not calibrated; suspect = lower end above 1.07.
print("conservative reading, one row at c = 0.572 (calibrated / conservative / suspect):")
for R in (4000, 5600, 8000, 12000):
    s = np.sqrt(0.572 / R)
    out = []
    for t in (1.03, 1.05, 1.07, 1.10):
        cal = norm.cdf((1.07 - Z * s - t) / s) - norm.cdf((0.93 + Z * s - t) / s)
        sus = norm.sf((1.07 + Z * s - t) / s)
        # conservative: lower end in (1, 1.07] and upper end >= 1.07 (else calibrated)
        lo_ok = norm.cdf((1.07 + Z * s - t) / s) - norm.cdf((1 + Z * s - t) / s)
        con = max(0.0, lo_ok - max(0.0, norm.cdf((1.07 - Z * s - t) / s) - norm.cdf((1 + Z * s - t) / s)))
        out.append(f"t {t:.2f}: {cal:.3f}/{con:.3f}/{sus:.3f}")
    print(f"  R = {R:6,}: " + "; ".join(out))
