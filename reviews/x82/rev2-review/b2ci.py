"""Rerun the b2.py plasmode arm (same seed and code) and give the delta-method 95% interval of
the SE ratio mean(se)/sd(psi), to ask whether an exact-null rule 'interval contains 1' passes."""
import numpy as np
rng = np.random.default_rng(3); n = 1000; D = 4000
W0 = rng.normal(size=n); g = lambda w: 1 / (1 + np.exp(-w)); A0 = rng.binomial(1, g(W0))
def fit(W, A, Y):
    X = np.column_stack([np.ones(n), A, W]); b = np.linalg.lstsq(X, Y, rcond=None)[0]
    Q1 = b[0] + b[1] + b[2] * W; QA = X @ b
    ic = A / g(W) * (Y - QA) + Q1; psi = ic.mean(); return psi, (ic - psi).std() / np.sqrt(n)
for mode in ("held", "plasmode"):
    est, se = [], []
    for d in range(D):
        if mode == "held": W, A = W0, A0
        else: W = W0[rng.integers(0, n, n)]; A = rng.binomial(1, g(W))
        Y = W + 0.5 * A + rng.normal(size=n)
        p, s = fit(W, A, Y); est.append(p); se.append(s)
    est, se = np.array(est), np.array(se)
    r = se.mean() / est.std(ddof=1)
    # delta method for log ratio: var(log mean se) + var(log sd)
    v = se.var(ddof=1) / (D * se.mean() ** 2) + (np.mean((est - est.mean()) ** 4) / est.var() ** 2 - 1) / (4 * D)
    lo, hi = r * np.exp(-1.96 * np.sqrt(v)), r * np.exp(1.96 * np.sqrt(v))
    print(f"{mode}: SE ratio {r:.4f}, 95% delta interval [{lo:.4f}, {hi:.4f}], contains 1: {lo <= 1 <= hi}")
