"""Summarise the pilot's draws: python read_pilot.py OUT.csv IN.parquet [IN.parquet ...]

A file whose name holds "_a" is a run of the adaptive law. One whose name holds "_b" is that law with
the learner this row tried first: SplineTransformer(6 uniform knots), StandardScaler, then
LogisticRegressionCV(Cs=6, cv=3) or a cross-validated ridge. Its inverse propensities had rare large
errors, so pilot.py now declares another learner. One whose name starts with "g_" repeats parametric draws
with the nuisance errors stored; size.py does not read it. One row per fit, estimand, strength and
end: standardized bias, SE ratio, and one-sided coverage of the shipped, normal and repaired limits.

The pilot did not run cf_y = cf_d = 0.1 (multiplier .1054). Its rows here are exact all the same, for
the bias, the SE ratio and the normal limit: on one draw the error of an end is linear in the
strength and its variance is quadratic, so three measured strengths give both.
"""

import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

FIT = ["law", "family", "folds", "n", "p", "estimand"]
MODERATE = float(np.sqrt(0.1 * 0.1 / 0.9))

parts = []
for name in sys.argv[2:]:
    base = name.rsplit("/", 1)[-1]
    law = "adaptive" if "_a" in base else "adaptive, first learner" if "_b" in base else "glm"
    law = "glm, errors stored" if base.startswith("g_") else law
    part = pd.read_parquet(name).assign(law=law)
    parts.append(part.reindex(columns=[*part.columns.union(["error_alpha", "error_q"])]))
frame = pd.concat(parts)
lost = frame[frame.strength.isna()].groupby(FIT).size()
frame = frame[frame.strength.notna()]


def moderate(frame):
    """The rows at the moderate strength, by interpolation within each draw."""
    index = [*FIT, "seed"]
    wide = frame.pivot(index=index, columns="strength")
    nodes = np.array(sorted(frame.strength.unique()))
    first = {name: wide[name].iloc[:, 0] for name in ("status", "error_alpha", "error_q")}
    out = pd.DataFrame(first, index=wide.index)
    for side in ("l", "u"):
        out[f"error_{side}"] = (
            np.interp(MODERATE, nodes[:2], [0.0, 1.0])
            * (wide[f"error_{side}"][nodes[1]] - wide[f"error_{side}"][nodes[0]])
            + wide[f"error_{side}"][nodes[0]]
        )
        weights = np.linalg.solve(np.vander(nodes[[0, 1, 3]], 3).T, np.vander([MODERATE], 3)[0])
        squares = wide[f"se_{side}"][nodes[[0, 1, 3]]].to_numpy() ** 2
        out[f"se_{side}"] = np.sqrt(squares @ weights)
        for level in (0.95, 0.975):
            slack = norm.ppf(level) * out[f"se_{side}"]
            signed = out[f"error_{side}"] * (1 if side == "l" else -1)
            out[f"w{side}{level}"] = signed <= slack
    return out.reset_index().assign(strength=round(MODERATE, 4))


frame = pd.concat([frame, moderate(frame)], ignore_index=True)
rows = []
for key, cell in frame.groupby([*FIT, "strength"]):
    for end, side in (("lower", "l"), ("upper", "u")):
        spread = cell[f"error_{side}"].std()
        row = dict(zip([*FIT, "strength"], key, strict=True), end=end, draws=len(cell))
        row["refused"] = int(lost.get(key[:6], 0))
        row["supported"] = (cell.status == "supported").mean()
        row["error_alpha_max"] = cell.error_alpha.max()
        # What the product-rate condition reads: sqrt(n) times the two nuisance errors.
        row["error_alpha"], row["error_q"] = cell.error_alpha.mean(), cell.error_q.mean()
        row["product"] = np.sqrt(key[3]) * (cell.error_alpha * cell.error_q).mean()
        row["bias_sd"] = cell[f"error_{side}"].mean() / spread
        row["se_ratio"] = cell[f"se_{side}"].mean() / spread
        for level in ("0.95", "0.975"):
            for rule, name in (("c", "shipped"), ("w", "normal"), ("m", "repaired")):
                row[f"{name}_{level[2:]}"] = cell[f"{rule}{side}{level}"].astype(float).mean()
        rows.append(row)
pd.DataFrame(rows).round(4).to_csv(sys.argv[1], index=False, lineterminator="\n")
