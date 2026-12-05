# Chi-square fallbacks through the shipped member: large-n (L0, L1 oracle) and clustered on an L1-type law.
# usage: fallback.py MODE R seed   MODE in {largeL0, largeL1, clusterL1, clusterL0}
import sys, numpy as np
from scipy.special import expit
sys.path.insert(0, "/home/user/cleverly-tmle/src")
from cleverly.validation._weight_calibration import member
mode, R, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); rng = np.random.default_rng(seed)
gh_x, gh_w = np.polynomial.hermite_e.hermegauss(40); gh_w = gh_w / gh_w.sum()
p1, p0 = [], []
for r in range(R):
    if mode.startswith("large"):
        n = 100_000; W1, W2 = rng.standard_normal((2, n)); lp = -1 + 0.8 * (W1 + W2) + (0.8 * W1 * W2 if mode == "largeL1" else 0)
        pi = expit(lp); A = (rng.random(n) < pi).astype(float); cl = None
    else:
        n = 2000; W1, W2 = rng.standard_normal((2, n)); lp = -1 + 0.8 * (W1 + W2) + (0.8 * W1 * W2 if mode == "clusterL1" else 0)
        cl = np.repeat(np.arange(200), 10); b = 2.0 * rng.standard_normal(200)[cl]
        A = (rng.random(n) < expit(lp + b)).astype(float)
        pi = expit(lp[:, None] + 2.0 * gh_x[None, :]) @ gh_w
    w = np.ones(n); z = np.zeros(n, bool)
    t1 = member("p1", "propensity", "1", "estimated", A, pi, w, cl, bound=(0., 1.), clipped=z)
    t0 = member("p0", "propensity", "0", "estimated", 1 - A, 1 - pi, w, cl, bound=(0., 1.), clipped=z)
    p1.append(t1.p_value); p0.append(t0.p_value)
p1, p0 = np.array(p1), np.array(p0)
from scipy.stats import beta
ub = lambda k, n: beta.ppf(0.99, k + 1, n - k)
k = int(np.sum(p1 < 0.0125)); k0 = int(np.sum(p0 < 0.0125))
print(f"{mode} R={R} seed={seed}: arm1 .0125 {k/R:.4f} (ub {ub(k,R):.4f}) .05 {np.mean(p1<.05):.4f} | arm0 .0125 {k0/R:.4f} (ub {ub(k0,R):.4f}) .05 {np.mean(p0<.05):.4f} | nan {np.isnan(p1).sum()}")
