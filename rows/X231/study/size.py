"""X231: the size of ``snmm-near-floor`` by plan section 5.

``python size.py ROWS REPS`` reads the second pilot's row blocks (plans branch ``claude/x231-pilot2``)
and the committed cell-floor draws (``tests/canonical/snmm_cell_floor/primary/reps.csv.gz``), and
prints the chance that every gated cell passes together at each number of kept fits. Inputs, as the
plan names them: the pooled values of the two pilots for the rare and dense cells, SE ratios
included, and the projection of the correction on the committed draws for ``bands``.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta, binom, norm

GATED = {"rare0": ("first", "modifier"), "rare1": ("modifier", "contrast"), "r04b": ("first", "modifier")}
# Pilot 1 (../pilot/results.md): (fits, coverage, RMS SE ratio) of each run.
PILOT1 = {
    ("rare0", "first"): [(3999, 0.947, 0.991), (3997, 0.948, 0.994)],
    ("rare0", "modifier"): [(3999, 0.943, 0.991), (3997, 0.947, 0.998)],
    ("rare1", "modifier"): [(1550, 0.949, 0.984), (1568, 0.950, 1.012)],
    ("rare1", "contrast"): [(1550, 0.938, 0.973), (1568, 0.950, 1.010)],
    ("r04b", "first"): [(3998, 0.950, 1.009)],
    ("r04b", "modifier"): [(3998, 0.951, 1.011)],
}
# The dense control was fitted in pilot 1 alone. The second intercept was not tabulated there: it takes nominal values.
DENSE = {"first": (0.955, 1.014), "second": (0.95, 1.0), "modifier": (0.949, 0.999), "contrast": (0.947, 0.999)}
RATIO, Z = (0.93, 1.07), norm.ppf(0.995)


def coverage_pass(p, size, low, high):
    hits = np.arange(int((low - 0.01) * size), int((high + 0.01) * size))
    a, b = beta.ppf(0.005, hits, size - hits + 1), beta.ppf(0.995, hits + 1, size - hits)
    ok = hits[(a >= low) & (b <= high)]
    return binom.cdf(ok[-1], size, p) - binom.cdf(ok[0] - 1, size, p) if len(ok) else 0.0


def ratio_pass(ratio, sd1, size):
    """The chance that ``ratio-hat +- z SE`` lies inside the band, SE = sd1 / sqrt(size)."""
    se = sd1 / size**0.5
    return max(norm.cdf((RATIO[1] - Z * se - ratio) / se) - norm.cdf((RATIO[0] + Z * se - ratio) / se), 0.0)


def ratio_reading(estimate, se):
    """The RMS SE ratio and the SD of its influence function, by the delta method."""
    e = estimate - estimate.mean()
    s2, v = (se**2).mean(), (e**2).mean()
    ratio = (s2 / v) ** 0.5
    return ratio, (0.5 * ratio * (se**2 / s2 - e**2 / v)).std()


rows, reps = Path(sys.argv[1]), sys.argv[2]
rare = {}
for cell, targets in GATED.items():
    fits = pd.concat([pd.read_csv(p) for p in sorted(rows.glob(f"{cell}-*.csv.gz"))])
    fits = fits[fits["error"].isna()].head(20_000)
    for target in targets:
        ratio, sd1 = ratio_reading(fits[f"{target}_error"], fits[f"{target}_se"])
        runs = [(len(fits), fits[f"{target}_covered"].mean(), ratio), *PILOT1[cell, target]]
        n, c, r = map(np.array, zip(*runs))
        pooled = (n @ c / n.sum(), n @ r / n.sum())
        low, high = beta.ppf([0.005, 0.995], [round(n @ c), round(n @ c) + 1], [n.sum() - round(n @ c) + 1, n.sum() - round(n @ c)])
        rare[cell, target] = (*pooled, sd1)
        print(f"{cell} {target:9s} pooled {n.sum()} fits: coverage {pooled[0]:.4f} [{low:.4f}, {high:.4f}], RMS SE ratio {pooled[1]:.4f} (SD {sd1:.2f}/sqrt R); below 0.945: {high < 0.945}")

draws = pd.read_csv(reps, low_memory=False)
draws = draws[draws["std_error"].notna() & draws["estimate"].notna() & draws["k_eff"].between(5, 10, inclusive="left") & (draws["arm"] == "glm_k10")]
bands = {}
for (law, size), g in draws.groupby(["law", "n"]):
    widen = (1 - 1 / g["k_eff"]) ** -0.5
    low = g["estimate"] - (g["estimate"] - g["ci_lower"]) * widen
    high = g["estimate"] + (g["ci_upper"] - g["estimate"]) * widen
    bands[law, size] = (((low <= g["truth"]) & (g["truth"] <= high)).mean(), *ratio_reading(g["estimate"], g["std_error"] * widen))
    print(f"bands {law:11s} n={size}: {len(g)} draws, projected coverage {bands[law, size][0]:.4f}, RMS SE ratio {bands[law, size][1]:.4f} (SD {bands[law, size][2]:.2f})")

for R in range(60_000, 130_000, 10_000):
    at = lambda values, size, low, high: float(np.prod([coverage_pass(c, size, low, high) * ratio_pass(r, s, size) for c, r, s in values]))
    a = at(rare.values(), R, 0.94, 0.97)
    b = at([(c, r, 0.8) for c, r in DENSE.values()], 20_000, 0.935, 0.965)
    d = at(bands.values(), 10_000, 0.92, 0.98)
    nominal = at([(0.945, r, s) for _, r, s in rare.values()], R, 0.94, 0.97)
    print(f"R = {R:,}: rare {a:.4f}, dense {b:.4f}, bands {d:.4f}, all {a * b * d:.4f}; rare if every target covers 0.945: {nominal:.4f}")
