"""Alternative: keep a yes/no interval and add the largest variance that the constant level can hide.

The set of risks that a level without an event leaves open is {p : prod(1 - p_i) >= alpha/2}.  The largest
sum c_i**2 p_i (1 - p_i) over it is a water-filling problem in u_i = -log(1 - p_i).  Equal c give the shipped
h(1 - h).  Saturated cell means: one background cell and one level.  usage: widen.py
Columns: draws with a constant level, chance of one, coverage today, h(1-h) supplement, this bound, and the
mean ratio of its standard error to today's."""
import numpy as np
from scipy.special import logit

def bound(c, alpha=0.05):
    c2, budget = np.sort(np.asarray(c, float) ** 2)[::-1], np.log(2 / alpha)
    def fill(lam):  # c2 * (2 e^{-2u} - e^{-u}) = lam on 0 <= u <= log 2
        x = (1 + np.sqrt(1 + 8 * np.minimum(lam / c2, 1))) / 4
        return -np.log(np.clip(x, 0.5, 1))
    lo, hi = 0.0, c2[0]
    if fill(0.0).sum() <= budget: u = fill(0.0)
    else:
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fill(mid).sum() > budget else (lo, mid)
        u = fill(hi)
    p = 1 - np.exp(-u)
    return float(np.sum(c2 * p * (1 - p)))

if __name__ == "__main__":
    g = np.random.default_rng(1)
    for name, N, r, m, p, H, big in [("a tenth treated", 360, .2, 16, .05, 2.25, 1), ("half treated", 200, .2, 100, .03, 2, 1),
            ("sparse, risk .5", 3000, .0023, 4, .5, 6, 1), ("overlap stress", 400, .5, 6, .5, 30, 1), ("one row of weight 40", 400, .5, 400, .001, 5.67, 40)]:
        B = 400000
        c = np.full(m, float(H)); q = np.full(m, p)
        if big > 1: c[0], q[0] = H * big, .5
        flat = int(g.binomial(B, np.prod(1 - q)))
        x = g.binomial(N, r, flat); x = x[(x > 0) & (x < N)]
        D = N + c.sum(); e = x / D; true = (N * r + np.sum(c * q)) / D
        V = N * (x / N) * (1 - x / N)
        h = 1 - .025 ** (1 / m); h = min(h, .5)
        out = []
        for add in (0, h * (1 - h) * np.sum(c ** 2), bound(c)):
            se = np.sqrt(V + add) / D
            out.append(np.mean(np.abs(logit(e) - logit(true)) * e * (1 - e) <= 1.96 * se))
        print(f"{name:22s} {len(x):7d} {len(x)/B:.3f}  " + "  ".join(f"{v:.3f}" for v in out) + f"  x{np.mean(np.sqrt(1 + bound(c)/V)):.2f}")
