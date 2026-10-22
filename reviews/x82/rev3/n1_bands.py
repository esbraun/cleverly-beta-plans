"""X82 rev 3, N1: equivalence bands for the generated-outcome and plasmode readings, and the
smallest default R at which a calibrated estimator passes all three readings with probability
>= 0.90.

Stub estimator: psi_r = T + b*sigma + sigma*Z_r, se_r = c*sigma*sqrt(chi2_k/k) (SE noise CV about
0.1), independent across r. A calibrated fit has b = 0, c = 1. Readings (each 95%):
  bias      : bias +- 1.96 * sd/sqrt(R) inside [-delta_b*sd, +delta_b*sd]
  SE ratio  : mean(se)/sd(psi), delta-method interval (joint moments of se_r and (psi_r-mean)^2)
              inside [1 - delta_s, 1 + delta_s]
  coverage  : two-sided Clopper-Pearson interval of mean 1(|psi_r - T| <= 1.96 se_r)
              inside [cov_lo, cov_hi]
"""
import numpy as np
from scipy import stats

DELTA_B, DELTA_S, COV_LO, COV_HI = 0.20, 0.15, 0.88, 0.99
K = 50          # SE noise degrees of freedom
REPS = 20000    # Monte Carlo replicates of the whole R-draw report
rng = np.random.default_rng(20261022)


def readings(R, b, c):
    z = rng.standard_normal((REPS, R))
    psi = b + z                                   # sigma = 1, T = 0
    se = c * np.sqrt(rng.chisquare(K, (REPS, R)) / K)
    m = se.mean(1)
    d = psi - psi.mean(1, keepdims=True)
    v = (d ** 2).mean(1)
    sd = psi.std(1, ddof=1)
    # bias reading
    bias = psi.mean(1)
    half = 1.96 * sd / np.sqrt(R)
    ok_b = (np.abs(bias) + half) <= DELTA_B * sd
    # SE-ratio reading, delta method on log(mean se) - 0.5 log(mean d^2)
    ratio = m / sd
    u = (se - m[:, None]) / m[:, None] - (d ** 2 - v[:, None]) / (2 * v[:, None])
    s_log = u.std(1, ddof=1) / np.sqrt(R)
    lo, hi = ratio * np.exp(-1.96 * s_log), ratio * np.exp(1.96 * s_log)
    ok_s = (lo >= 1 - DELTA_S) & (hi <= 1 + DELTA_S)
    # coverage reading
    cov = (np.abs(psi) <= 1.96 * se).sum(1)
    cp_lo = np.where(cov > 0, stats.beta.ppf(0.025, cov, R - cov + 1), 0.0)
    cp_hi = np.where(cov < R, stats.beta.ppf(0.975, cov + 1, R - cov), 1.0)
    ok_c = (cp_lo >= COV_LO) & (cp_hi <= COV_HI)
    return ok_b.mean(), ok_s.mean(), ok_c.mean(), (ok_b & ok_s & ok_c).mean()


print(f"bands: |bias| <= {DELTA_B} SD; SE ratio in [{1-DELTA_S:.2f}, {1+DELTA_S:.2f}]; "
      f"coverage in [{COV_LO}, {COV_HI}]; {REPS} replicates per row")
print("calibrated stub (b=0, c=1): P(pass) per reading and joint")
for R in (100, 200, 300, 400, 500, 600):
    pb, ps, pc, pj = readings(R, 0.0, 1.0)
    print(f"  R={R}: bias {pb:.4f}  SE ratio {ps:.4f}  coverage {pc:.4f}  joint {pj:.4f}")
R0 = 400
print(f"stubs at R={R0}: P(pass) per reading and joint")
for lab, b, c in (("SE ratio 0.97", 0.0, 0.97), ("SE ratio 1.05", 0.0, 1.05),
                  ("SE ratio 0.85 (mutation)", 0.0, 0.85), ("SE ratio 1.20 (mutation)", 0.0, 1.20),
                  ("bias 0.10 SD", 0.10, 1.0), ("bias 0.35 SD (mutation)", 0.35, 1.0)):
    pb, ps, pc, pj = readings(R0, b, c)
    print(f"  {lab}: bias {pb:.4f}  SE ratio {ps:.4f}  coverage {pc:.4f}  joint {pj:.4f}")
print("b2.py plasmode reading (SE ratio 0.9714, 95% delta interval [0.9495, 0.9938]) "
      f"inside [{1-DELTA_S:.2f}, {1+DELTA_S:.2f}]: {0.9495 >= 1-DELTA_S and 0.9938 <= 1+DELTA_S}")
