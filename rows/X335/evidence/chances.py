"""Chance that each gated cell of the study passes, from the pilots in summary.csv.

The true value is drawn around the pilot's reading with the error of the declared sizing draws, and
the study's reading around the true value. SE ratio: standard error .707 / sqrt(draws) of its value (.872 in R1),
99% interval inside .93 to 1.07; P1 and P2 may also read conservative (interval wholly above 1, lower
end at or below 1.07, coverage floor met). Coverage: exact 99% interval, lower end at or above .92,
and for P1 and P2 upper end at or below .98. Prints one row per cell and the sum of the misses.
"""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import beta

# cell: (pilot, sizing draws, study draws, CPU seconds a fit)
CELLS = {
    "P1": ("study", 8000, 16000, 2.6), "P2": ("study3", 8000, 16000, 6.5),
    "U1": ("null_v10", 4000, 8000, 2.6), "U2": ("weak", 4000, 8000, 2.6), "U3": ("const05", 4000, 8000, 2.6),
    "U4": ("only1", 8000, 16000, 2.6), "U5": ("only2", 8000, 16000, 2.6), "U6": ("null3", 8000, 16000, 6.5),
    "U7": ("null_v5", 8000, 16000, .8), "U8": ("null_n500", 4000, 8000, .6), "U9": ("const05_3", 8000, 16000, 6.5),
    "R1": ("rare", 32000, 64000, 2.6), "O1": ("null_v10", 4000, 8000, 2.6), "O2": ("null_v10", 4000, 8000, 2.6),
    "O3": ("null_v10", 4000, 8000, 2.6),
}
# R1: three sets of draws together (this pilot, the plan review, the check), and their measured spread over the ratio (.83 / .952)
READ = {"R1": (.933, .952, .872)}
Z, DRAWS = 2.5758, 400_000
rng = np.random.default_rng(335)
table = pd.read_csv(Path(__file__).with_name("summary.csv")).set_index("cell")


def reading(ratio, size, spread=.7071):
    seen = ratio * (1 + spread / np.sqrt(size) * rng.standard_normal(DRAWS))
    half = Z * spread / np.sqrt(size) * seen
    return seen - half, seen + half


rows = []
for cell, (pilot, m, size, _) in CELLS.items():
    c, r, spread = READ.get(cell, (table.exactg_cov[pilot], table.exactg_ratio[pilot], .7071))
    true_r = r * (1 + spread / np.sqrt(m) * rng.standard_normal(DRAWS))
    true_c = np.clip(c + np.sqrt(c * (1 - c) / m) * rng.standard_normal(DRAWS), 0, 1)
    k = np.arange(size + 1)
    floor = np.nan_to_num(beta.ppf(.005, k, size - k + 1), nan=0.0) >= .92
    top = np.nan_to_num(beta.ppf(.995, k + 1, size - k), nan=1.0) <= .98
    hits = rng.binomial(size, true_c)
    cover = floor[hits] & (top[hits] if cell[0] == "P" else True)
    lo, hi = reading(true_r, size, spread)
    inside = (lo >= .93) & (hi <= 1.07)
    conservative = (lo > 1) & (lo <= 1.07) & ~inside if cell[0] == "P" else np.zeros(DRAWS, bool)
    ok = cover & (inside | conservative | (cell == "U8"))
    rows.append(dict(cell=cell, pilot=pilot, coverage=c, ratio=r, sizing=m, study=size, passes=ok.mean(),
                     calibrated=(cover & inside).mean(), conservative=(cover & conservative).mean()))
out = pd.DataFrame(rows)
print(out.round(4).to_string(index=False))
print("sum of the misses", round((1 - out.passes).sum(), 4))
for size in sorted({CELLS[c][2] for c in ("P1", "P2")}):
    lo, hi = reading(1.10, size)
    print("a true ratio of 1.10 reads conservative at", size, "draws:", round(((lo > 1) & (lo <= 1.07)).mean(), 4))
hours = lambda j: sum(v[j] * v[3] for v in CELLS.values()) / 3600
print("CPU-hours of the gated cells: sizing", round(hours(1)), "study", round(hours(2)))
