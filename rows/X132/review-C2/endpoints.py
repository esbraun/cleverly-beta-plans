"""Above PAIR_CAP: a redraw from run endpoints alone (continuous-time limit).
Zeros form a unit-rate Poisson process in log Omega on (log Omega_0, log Omega_K]; each zero
contributes Omega at the point (no grid overshoot). Compared with the exact discrete redraw on
runs with small and with large per-step hazards."""
import numpy as np
from scipy.stats import ks_2samp
rng = np.random.default_rng(11)

def run(K, hi):
    lam = rng.uniform(0.0, hi, K)
    M0 = 3.0
    M = M0 / np.concatenate([[1.0], np.cumprod(1 - lam)[:-1]])
    om = M / (1 - lam)
    return lam, M, om, M0

for K, hi in ((2000, 0.002), (400, 0.03), (40, 0.25)):
    lam, M, om, M0 = run(K, hi)
    A = om[-1] - M0
    R = 100_000
    z = rng.random((R, K)) < lam
    d = A - (z * om).sum(axis=1)
    a, b = np.log(M0), np.log(om[-1])
    c = np.full(R, A)
    for r in range(R):
        t = a
        while True:
            t += rng.exponential()
            if t > b:
                break
            c[r] -= np.exp(t)
    print(f"K={K} max lam={hi}: mean direct {d.mean():.3f} endpoints {c.mean():.3f}; "
          f"var ratio {c.var()/d.var():.4f}; KS p={ks_2samp(d, c).pvalue:.3g}; "
          f"0.0025 upper quantile direct {np.quantile(d,0.9975):.1f} endpoints {np.quantile(c,0.9975):.1f}")
