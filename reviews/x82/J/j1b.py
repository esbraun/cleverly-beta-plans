"""X82 part J plan check j1b: how much of its own dose a unit keeps under each placebo.

Same law as j1 at the narrow band h = 0.1.  The restricted swap chain runs 50 proposals per unit
(five times j1's), so a mixing objection to j1 does not apply.  "own" is the share of units whose
placebo dose is their observed dose; corr is the correlation of the placebo dose's within-band
position with the observed position (0 for an exact placebo).
"""
import numpy as np

def fit_slope(y, a, w):
    x = np.column_stack([np.ones_like(w), a, w, w**2])
    return np.linalg.lstsq(x, y, rcond=None)[0][1]

def restricted(a, lo, hi, rng, sweeps):
    a = a.copy(); n = a.size
    pairs = rng.integers(n, size=(sweeps * n, 2))
    for i, j in pairs:
        if lo[i] <= a[j] <= hi[i] and lo[j] <= a[i] <= hi[j]:
            a[i], a[j] = a[j], a[i]
    return a

rng = np.random.default_rng(20261023)
n, R, D, h = 400, 10, 200, 0.1
out = {"band-rank": ([], [], []), "restricted": ([], [], [])}
for d in range(D):
    w = rng.uniform(size=n); lo = 2 * w; hi = lo + h
    a = lo + h * rng.beta(2, 2, size=n)
    y = a + np.sin(6 * w) + rng.normal(size=n)
    u = (a - lo) / h
    for name in out:
        s, own, cor = out[name]
        draws = [lo + rng.permutation(u) * h if name == "band-rank" else restricted(a, lo, hi, rng, 50)
                 for _ in range(R)]
        s.append(np.mean([fit_slope(y, p, w) for p in draws]))
        own.append(np.mean([np.mean(p == a) for p in draws]))
        cor.append(np.mean([np.corrcoef((p - lo) / h, u)[0, 1] for p in draws]))
for name, (s, own, cor) in out.items():
    print(f"{name:10s}: mean slope {np.mean(s):+.3f} (MC SE {np.std(s)/np.sqrt(D):.3f}); "
          f"own-dose share {np.mean(own):.3f}; position correlation {np.mean(cor):+.3f}")
