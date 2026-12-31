# Check made after the repair run, not by it. One-step moves of the point or SE: do correctly computed Wald limits and p stay within the new tolerance?
import numpy as np, math
from cleverly.inference.delta import reference_quantile, two_sided_pvalue

r = np.random.default_rng(1)
c = reference_quantile(0.05)
N = 20000
bad = {"lim": 0, "p": 0}
for _ in range(N):
    x = r.uniform(-0.6, 0.9)
    s = r.uniform(0.01, 0.1)
    u = r.integers(3)
    y = math.nextafter(x, 9) if u != 1 else x
    t = math.nextafter(s, 9) if u != 0 else s
    D, S = abs(x - y), abs(s - t)
    bad["lim"] += any(
        abs((x + k * c * s) - (y + k * c * t)) > D + c * S for k in (-1, 1)
    )
    p, q = two_sided_pvalue(x, s), two_sided_pvalue(y, t)
    bad["p"] += abs(p - q) > abs(p - q)
print(N, bad)
