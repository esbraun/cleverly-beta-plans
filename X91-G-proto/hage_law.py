import numpy as np, pandas as pd
def rates(X1, X2, X3, Z):
    h1 = np.exp(-1.5 + X1 - X2 + 0.5 * X3 - 1.0 * Z); h2 = np.exp(-2 - X1 + X2 - 0.5 * X3 - 0.5 * Z)
    return h1, h2
def hage(n, seed):
    rng = np.random.default_rng(seed)
    f = rng.integers(0, 3, n); X1 = (f == 1).astype(float); X2 = (f == 2).astype(float); X3 = rng.normal(size=n)
    Z = rng.binomial(1, 1 / (1 + np.exp(-(X1 - X2 + X3))))
    h1, h2 = rates(X1, X2, X3, Z)
    T = rng.exponential(1 / (h1 + h2)); cause = np.where(rng.uniform(size=n) < h1 / (h1 + h2), 1, 2)
    C = rng.exponential(1 / 0.15, n)
    return pd.DataFrame(dict(time=np.minimum(T, C), event=np.where(T <= C, cause, 0), Z=Z, X1=X1, X2=X2, X3=X3))
def truth(H, m=2_000_000):
    rng = np.random.default_rng(99)
    f = rng.integers(0, 3, m); X1 = (f == 1) * 1.0; X2 = (f == 2) * 1.0; X3 = rng.normal(size=m)
    out = {}; F = {}
    for z in (0, 1):
        h1, h2 = rates(X1, X2, X3, z); h = h1 + h2
        for j, hj in ((1, h1), (2, h2)):
            for t in H:
                F[z, j, t] = float(np.mean(hj / h * (1 - np.exp(-t * h))))
                out[f"cif_regimen[{z}, {j} @ t={t:g}]"] = F[z, j, t]
    for j in (1, 2):
        for t in H:
            out[f"ate_regimen[1 vs 0, {j} @ t={t:g}]"] = F[1, j, t] - F[0, j, t]
    return out
