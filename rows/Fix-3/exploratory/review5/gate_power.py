"""Review 5: power of study 2's gate clauses (exact binomial) and the predicted width cost on C3
(population moments of the true curve by quadrature; no sampling, no fit).
Usage: python gate_power.py"""
import numpy as np
from scipy import stats
from scipy.stats import binom
from scipy.special import expit
def lo_ok(R, thr=.92):
    k = np.arange(R + 1); return np.where(k > 0, stats.beta.ppf(.005, np.maximum(k, 1), R - k + 1), 0.) >= thr
def hi_ok(R, thr=.98):
    k = np.arange(R + 1); return np.where(k < R, stats.beta.ppf(.995, k + 1, np.maximum(R - k, 1)), 1.) <= thr
def tail_fire(rate, R):
    k = np.arange(R + 1); lo = np.where(k > 0, stats.beta.ppf(.005, np.maximum(k, 1), R - k + 1), 0.)
    return binom.pmf(k, R, rate)[lo > .0375].sum()
for R in (2000, 4000):
    k = np.arange(R + 1)
    print(f"R={R}: lower leg fails at coverage .930 {binom.pmf(k,R,.930)[~lo_ok(R)].sum():.3f}, .9285 {binom.pmf(k,R,.9285)[~lo_ok(R)].sum():.3f}, .935 {binom.pmf(k,R,.935)[~lo_ok(R)].sum():.3f}; "
          f"upper leg fails at .960 {binom.pmf(k,R,.960)[~hi_ok(R)].sum():.4f}, .965 {binom.pmf(k,R,.965)[~hi_ok(R)].sum():.3f}, .970 {binom.pmf(k,R,.970)[~hi_ok(R)].sum():.3f}")
    print(f"   tail clause fires at .040 {tail_fire(.040,R):.3f} .045 {tail_fire(.045,R):.3f} .050 {tail_fire(.050,R):.3f} .055 {tail_fire(.055,R):.3f} .058 {tail_fire(.058,R):.4f}")
# C3 ey[1][V=2]: population curve u = A/g (Y - Q1) + Q1 - psi over stratum-2 rows, Laplace errors b1 = 1.2
xs, ws = np.polynomial.legendre.leggauss(80); W = xs; pw = ws / ws.sum()   # W ~ U(-1, 1)
g = expit(-0.3 + 0.8 * W - 0.3 * 2); q1 = 1 + 0.7 + 0.5 * W + 0.3 * 2; psi = np.sum(pw * q1); c = q1 - psi; b = 1.2
le = {2: 2 * b**2, 4: 24 * b**4, 6: 720 * b**6}            # Laplace central moments
def mom(k):  # E[u^k], u = A e / g + c, e independent symmetric
    tot = 0.
    for j in range(0, k + 1, 2):
        ej = 1.0 if j == 0 else le[j]
        from math import comb
        tot = tot + comb(k, j) * np.sum(pw * c**(k - j) * (g * ej / g**j if j > 0 else 1.0))
    return tot
m2, m3, m4, m6 = mom(2), mom(3), mom(4), mom(6)
m = 2500 * 0.12
kap = m4 / m2**2; g3 = m3 / m2**1.5
vg = (m6 / m2**3 - 6 * kap + 9 + 35 * 0) / m                # var of sample skewness, symmetric approximation
sda = np.sqrt(vg) / (6 * np.sqrt(m)); Ea = sda * np.sqrt(2 / np.pi)
t = stats.t.ppf(.975, max(2 * m / (kap - 1), 5)); K = 2 * 1.95996**2 + 1
print(f"C3 ey[1][V=2]: m {m:.0f}, curve skew {g3:+.3f}, kurtosis {kap:.1f}, mu6/mu2^3 {m6/m2**3:.0f}, nu_pop {2*m/(kap-1):.1f}; sd(a_hat) {sda:.4f}, E|a_hat| {Ea:.4f}; "
      f"predicted mean width ratio over capped t {1 + K*Ea/(2*t):.3f}")
