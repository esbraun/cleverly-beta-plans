from own import *
from scipy.stats import binom
def cell(t):
    u, x, b = t
    w = .5 * binom.pmf(x, 2376, 42 / 2400) * binom.pmf(b, 24, 42 / 2400)
    s = limit(hard(u, x, b))
    if s is None: return np.zeros(7)
    T = 54 / 2424
    return w * np.array([1, *(v for y in s[:3] for v in (y.ci[0] <= T <= y.ci[1], np.ptp(y.ci)))])
if __name__ == "__main__":
    with Pool(4) as p:
        print("mass, old cover/width, plan, limit", np.sum(p.map(cell, [(u, x, b) for u in (0, 1) for x in range(18, 76) for b in range(4)]), 0).round(5))
