"""Family-wise pass probability of the SE-ratio + coverage calibration gate, perfect calibration."""
import numpy as np
from scipy.stats import beta, norm
rng = np.random.default_rng(46)
Z = 2.576
def cp(k, n, level=0.99):
    a = (1 - level) / 2
    lo = beta.ppf(a, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - a, k + 1, n - k) if k < n else 1.0
    return lo, hi
def cell_pass(est, se, B=1000):
    R = est.size
    idx = rng.integers(0, R, size=(B, R))
    ratios = se[idx].mean(1) / est[idx].std(1, ddof=1)
    lo, hi = np.quantile(ratios, [0.005, 0.995])
    cov = int(np.sum(np.abs(est) <= 1.96 * se))
    clo, chi = cp(cov, R)
    return lo >= 0.93 and hi <= 1.07 and clo >= 0.92 and chi <= 0.98
# 4 cells: LTMLE/SDR x static/dynamic. corr(LTMLE,SDR)=0.99, corr(static,dynamic)=0.5
C = np.array([[1, .5, .99, .5*.99], [.5, 1, .5*.99, .99], [.99, .5*.99, 1, .5], [.5*.99, .99, .5, 1]])
L = np.linalg.cholesky(C)
for R in (2400, 2800, 3200, 3600, 4000):
    passes, single = 0, 0
    M = 300
    for _ in range(M):
        e = rng.standard_normal((R, 4)) @ L.T
        se = np.exp(0.03 * rng.standard_normal((R, 4)))  # reported SE varies 3% around truth
        ok = [cell_pass(e[:, j], se[:, j]) for j in range(4)]
        passes += all(ok); single += ok[0]
    print(f"R={R}: single-cell {single/M:.3f}  family(4) {passes/M:.3f}", flush=True)
