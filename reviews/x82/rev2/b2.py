"""X82 rev 2, B2: level target E[Y^1]. Held design (W, A fixed) versus plasmode with W
resampled from the empirical W law and A drawn from a frozen g. Known-g AIPW, OLS outcome."""
import numpy as np
rng = np.random.default_rng(3); n = 1000; D = 4000
W0 = rng.normal(size=n); g = lambda w: 1 / (1 + np.exp(-w)); A0 = rng.binomial(1, g(W0))
def fit(W, A, Y):
    X = np.column_stack([np.ones(n), A, W]); b = np.linalg.lstsq(X, Y, rcond=None)[0]
    Q1 = b[0] + b[1] + b[2] * W; QA = X @ b
    ic = A / g(W) * (Y - QA) + Q1; psi = ic.mean(); return psi, (ic - psi).std() / np.sqrt(n)
for mode in ("held", "plasmode"):
    est, se, cov = [], [], []
    for d in range(D):
        if mode == "held": W, A = W0, A0; T = np.mean(W0) + 0.5
        else:
            W = W0[rng.integers(0, n, n)]; A = rng.binomial(1, g(W)); T = np.mean(W0) + 0.5  # exact truth over the empirical W law
        Y = W + 0.5 * A + rng.normal(size=n)
        p, s = fit(W, A, Y); est.append(p); se.append(s); cov.append(abs(p - T) < 1.959964 * s)
    est = np.array(est); se = np.array(se)
    bias = est.mean() - T
    print(f"{mode}: bias {bias:+.5f} (MC SE {est.std() / np.sqrt(D):.5f}); SD {est.std():.5f}; mean SE {se.mean():.5f}; "
          f"SE ratio {se.mean() / est.std():.3f}; coverage {np.mean(cov):.4f}")
H2 = np.mean(A0 / g(W0) ** 2); print(f"held-design prediction sqrt(1 + Var_n(W)/E_n[A/g^2]) = {np.sqrt(1 + W0.var() / H2):.3f}")
