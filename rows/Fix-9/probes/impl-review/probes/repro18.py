import numpy as np
import cleverly.learners.density as dm
from cleverly.learners.density import ConditionalDensity
rng = np.random.default_rng(5)
for trial in range(19):
    B = rng.integers(3, 15)
    widths = rng.uniform(0.05, 2.0, B)
    e = np.concatenate([[0.0], np.cumsum(widths)]) + rng.normal()
    n = 6
    p = rng.dirichlet(np.ones(B) * rng.uniform(0.3, 3), n)
    mask = rng.random((n, B)) < 0.15
    p[mask] = 10 ** rng.uniform(-14, -9, mask.sum())
    p /= p.sum(1, keepdims=True)
    occ = rng.random(B) < 0.85
    use_support = trial % 2 == 0
    if use_support:
        lo = e[0] + rng.uniform(-0.5, 0.4, n) * (e[-1] - e[0])
        hi = lo + rng.uniform(0.05, 1.2, n) * (e[-1] - e[0])
        sup = (lo, hi)
    else:
        sup = None
    if trial == 18:
        break
    if use_support: pass
    # replicate the rng draws of integrate.py for points
    x, w = np.polynomial.legendre.leggauss(40)
    v = rng.uniform(e[0]-0.2, e[-1]+0.2, n)
r = 3
np.set_printoptions(precision=17)
print("edges", e); print("p", p[r]); print("support", sup[0][r], sup[1][r])
d = ConditionalDensity(p[r:r+1], e, occ, (sup[0][r:r+1], sup[1][r:r+1]))
k = d._knots()
print("scale", k.scale, "link", k.link, "value", k.value, "secant", k.secant)
print("mass", d.mass_between(e[0]-1, e[-1]+1))
for b in range(len(e)-1):
    print(b, d.mass_between(e[b], e[b+1]))
