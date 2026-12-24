"""Pass probabilities of the X326 study, from pilot.csv: python size.py

The pilot has 270 to 750 draws a fit, too few for a cell's own coverage (error .008). The predicted
coverage is Phi(z r - b), whose two inputs are pooled the way the theory of plan section 2 allows:
the standardized bias b is proportional to p / sqrt(n) within a family, estimand, strength, end and
fold count, and the SE ratio r is one number per family, estimand, strength and end
across the fits at n = 2,000 or more. The adaptive runs, at 5 and 10 covariates, are pooled in the same way.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta as beta_law
from scipy.stats import binom, norm

DRAWS = (12_000, 16_000, 20_000, 24_000)
data = pd.read_csv(Path(__file__).with_name("pilot.csv"))
data["x"] = data.p / np.sqrt(data.n)
KEY = ["law", "family", "estimand", "strength", "end"]

#: fit name: law, family, folds, n, p, largest strength
CELLS = {}
for family in ("gaussian", "binomial"):
    for folds in (5, 10):
        CELLS[f"crossed {family} {folds}"] = ("glm", family, folds, 2000, 10, 0.11)
    CELLS[f"large {family} 10"] = ("glm", family, 10, 8000, 20, 0.11)
    CELLS[f"adaptive {family} 10"] = ("adaptive", family, 10, 2000, 10, 0.11)
CELLS["in sample binomial"] = ("glm", "binomial", 0, 2000, 10, 0.71)


def predicted():
    rows = []
    for name, (law, family, folds, n, p, top) in CELLS.items():
        pool = data[(data.law == law) & (data.family == family) & (data.folds == folds)]
        skipped = (0.4629, 0.2739) if top < 0.2 else (0.4629, 0.1054)
        pool = pool[(pool.strength < top) & ~pool.strength.isin(skipped)]
        for key, cell in pool.groupby(KEY):
            big = cell[cell.n >= 2000]
            use = cell
            slope = (use.draws * use.x * use.bias_sd).sum() / (use.draws * use.x**2).sum()
            ratio = np.average(big.se_ratio, weights=big.draws)
            bias = slope * p / np.sqrt(n) * (1 if key[4] == "upper" else -1)
            row = dict(fit=name, estimand=key[2], strength=key[3], end=key[4], bias=bias)
            for level in (0.95, 0.975):
                row[level] = norm.cdf(norm.ppf(level) * ratio + bias)
            rows.append(row | {"ratio": ratio})
    return pd.DataFrame(rows)


def passes(truth, draws, low, high):
    """The probability that the 99% exact interval of the coverage lies inside [low, high]."""
    hits = np.arange(draws + 1)
    lower = beta_law.ppf(0.005, hits, draws - hits + 1)
    upper = beta_law.ppf(0.995, hits + 1, draws - hits)
    inside = hits[(np.nan_to_num(lower) >= low) & (np.nan_to_num(upper, nan=1.0) <= high)]
    return binom.cdf(inside[-1], draws, truth) - binom.cdf(inside[0] - 1, draws, truth)


if __name__ == "__main__":
    frame = predicted()
    pd.set_option("display.width", 200)
    print(frame.sort_values(0.95).groupby("fit").head(1).round(4).to_string(index=False))
    adaptive = frame.fit.str.startswith("adaptive").to_numpy()
    for name, part in (("parametric", frame[~adaptive]), ("all", frame)):
        for draws in DRAWS:
            default = passes(part[0.95].to_numpy(), draws, 0.92, 0.98)
            upper = passes(part[0.975].to_numpy(), draws, 0.955, 1.0)
            joint = max(0.0, 1 - (1 - default).sum() - (1 - upper).sum())
            print(
                f"{name}: {len(part)} cells a level, {draws} draws, lowest {default.min():.4f},"
                f" all at .95 {default.prod():.4f}, all at .975 {upper.prod():.4f},"
                f" both, by the sum of the misses {joint:.4f}"
            )
