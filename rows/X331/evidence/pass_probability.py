"""X331: the chance that a cell passes, by exact binomial sums over its Clopper-Pearson gate.

python pass_probability.py    prints the table of plan section 5. `averaged` draws the true coverage from
the Beta posterior of the pilot's count, so the pilot's own error is in it.
"""
import numpy as np
from scipy.stats import beta, binom

CELLS = {  # name: draws that gate, pilot coverage, pilot draws, ceiling
    "P1": (8000, .9543, 5824, True), "P2": (8000, .9510, 2144, True), "P3": (8000, .9412, 2688, True),
    "P4": (8000, .9427, 6208, True), "P5": (8000, .9375, 3200, True), "P6": (8000, .9722, 720, False),
    "C1": (8000, .972, 752, False), "C2 marginal": (6400, .979, 285, False), "C2 stratum 0": (6300, .960, 278, False),
    "C2 stratum 1": (6300, .982, 278, False), "C3 no one": (6300, .9764, 719, False), "C3 everyone": (6100, .9587, 703, False),
    "E1": (7000, .9652, 862, False),
    "C4 level 0": (5400, .973, 337, False), "C4 level 1": (7600, .977, 471, False),
}


def accepted(n, ceiling):
    k = np.arange(n + 1)
    low, high = beta.ppf(.005, k, n - k + 1), beta.ppf(.995, k + 1, n - k)
    return k[(low >= .92) & ((high <= .98) | (not ceiling))]


total = averaged_total = 1.0
rng = np.random.default_rng(331)
for name, (n, pilot, size, ceiling) in CELLS.items():
    ok = accepted(n, ceiling)
    chance = lambda p: binom.cdf(ok[-1], n, p) - binom.cdf(ok[0] - 1, n, p)
    hits = pilot * size
    averaged = chance(rng.beta(hits + .5, size - hits + .5, 20000)).mean()
    total, averaged_total = total * chance(pilot), averaged_total * averaged
    print(f"{name:13} n={n} pilot={pilot:.4f} passes={chance(pilot):.4f} averaged={averaged:.3f}  at .935: {chance(.935):.3f}")
    if name == "P6":
        print(f"P1 to P6: {total:.4f}, averaged {averaged_total:.3f}")
print(f"all: {total:.4f}, averaged {averaged_total:.3f}")
