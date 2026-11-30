"""Rev 2 check (M7): end-of-study means of the panel law under never and always, K = 1 to 3."""
import numpy as np
from scipy.special import expit
rng = np.random.default_rng(8); n = 2_000_000
W1, W2 = rng.normal(size=n), rng.normal(size=n)
for K in (1, 2, 3):
    for name, top in (("never", 0.0), ("always", 1.0)):
        prev = 0.0; s = 0.0; L = np.zeros(n)
        for k in range(1, K + 1):
            L = np.zeros(n) if k == 1 else (rng.uniform(size=n) < expit(-0.3 + 0.5 * W1 + 0.6 * prev)).astype(float)
            s = s + 0.5 * top; prev = top
        print(K, name, round(expit(-0.4 + 0.4 * W1 + 0.3 * W2 + s + 0.4 * L).mean(), 3))
