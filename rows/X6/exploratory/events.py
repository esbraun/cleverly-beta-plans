"""Expected events per 1,000 by arm and cause at each law's first event-time quartile (X6 plan 5.1)."""
import sys
import numpy as np
from scipy.special import expit
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import continuous_survival_law as law

def draw(n, seed, c2=-2.0, omega=law.OMEGA):
    rng = np.random.default_rng(seed)
    f = rng.integers(0, 3, n); x1, x2 = (f == 1) * 1.0, (f == 2) * 1.0; x3 = rng.normal(size=n)
    z = rng.binomial(1, expit(omega[0] * x1 + omega[1] * x2 + omega[2] * x3)).astype(float)
    x4 = (x3 < 1) * 1.0
    h1 = np.exp(-1.5 + x1 - x2 + 0.5 * x3 - z + law.BETA * z * x4)
    h2 = np.exp(c2 - x1 + x2 - 0.5 * x3 - 0.5 * z)
    t = rng.exponential(1 / (h1 + h2)); cause = np.where(rng.uniform(size=n) < h1 / (h1 + h2), 1, 2)
    c = rng.exponential(1 / law.CENSORING_RATE, n)
    return np.minimum(t, c), np.where(t <= c, cause, 0), z

for label, kw in {"base": {}, "V1 c2=-2.6": {"c2": -2.6}, "V2 omega=(2,-1,1.5)": {"omega": (2, -1, 1.5)}}.items():
    T, E, Z = draw(1_000_000, 11, **kw)
    q = np.quantile(T[E > 0], [0.25, 0.5, 0.75])
    cells = {f"arm{a} cause{j}": round(((Z == a) & (E == j) & (T <= q[0])).mean() * 1000, 1) for a in (1, 0) for j in (1, 2)}
    print(label, "quartiles", q.round(2), "events/1k by q1:", cells)
