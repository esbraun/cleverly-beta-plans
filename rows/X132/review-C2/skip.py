"""Plan C2 2.2, the redraw within a run of censoring steps.
Run: steps k = 1..K with hazards lam_k, M_{k-1} held at the observed surviving path
(M_k = M_{k-1}/(1 - lam_k)), Omega_k = M_{k-1}/(1 - lam_k).
Drawn sum = A_run - sum_{zero draws} M_{k-1}/(1 - lam_k).
(1) direct independent Bernoulli draws; (2) the plan's skip sampler on cumulative -log(1 - lam);
(3) the same skip sampler written on Omega alone (H_k = log(Omega_k / Omega_0)), showing that
    the run needs only its Omega path: A_run = Omega_K - M_0, a zero contributes Omega_k.
"""
import numpy as np
from scipy.stats import ks_2samp

rng = np.random.default_rng(7)
K = 400
lam = rng.uniform(0.0, 0.03, K)
lam[rng.random(K) < 0.3] = 0.0                    # event-only grid times: no censoring jump
M0 = 3.0
M = M0 / np.concatenate([[1.0], np.cumprod(1 - lam)[:-1]])   # M_{k-1}
omega = M / (1 - lam)
A_run = np.sum(M * lam / (1 - lam))
assert np.isclose(A_run, omega[-1] - M0)
contrib = M / (1 - lam)
R = 200_000

def direct(R):
    z = rng.random((R, K)) < lam
    return A_run - (z * contrib).sum(axis=1)

H = np.cumsum(-np.log1p(-lam))
def skip(R, H, contrib):
    out = np.full(R, A_run)
    for r in range(R):
        level = 0.0
        while True:
            level += rng.exponential()
            k = np.searchsorted(H, level, side="left")   # first k with H_k >= level
            if k >= K:
                break
            out[r] -= contrib[k]
            level = H[k]
    return out

d = direct(R)
s = skip(R // 4, H, contrib)
Hom = np.log(omega / M0)
s2 = skip(R // 4, Hom, omega)
print("mean  direct %.4f  skip %.4f  skip-on-Omega %.4f" % (d.mean(), s.mean(), s2.mean()))
print("var   direct %.4f  skip %.4f  skip-on-Omega %.4f  predictable %.4f"
      % (d.var(), s.var(), s2.var(), np.sum(M**2 * lam / (1 - lam))))
print("KS direct vs skip p=%.3f; direct vs skip-on-Omega p=%.3f"
      % (ks_2samp(d, s).pvalue, ks_2samp(d, s2).pvalue))
print("max |H - log(Omega/M0)| = %.2e" % np.max(np.abs(H - Hom)))
