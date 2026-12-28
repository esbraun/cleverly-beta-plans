import numpy as np
def sites(n, J, sigma, seed=1):
    s = np.random.default_rng(seed).lognormal(0, sigma, J); return np.maximum(1, np.round(s * n / s.sum())).astype(int)
def households(n):
    return np.random.default_rng(1).choice([1,2,3,4,5,6,7,8], p=[.28,.35,.15,.12,.06,.02,.015,.005], size=int(n/2.5))
