# ruff: noqa: E402 (the arguments are set before the probes are imported)
"""Findings 1 and 4: the ends and limits of a plain bound, on their original scale.

    PYTHONPATH=. python plain_probe.py OUT.csv CELL N DRAWS JOBS LEARNER...
Run from the root of a checkout. Every learner is fitted to the same draws in the same folds, beside
the true nuisance functions. LEARNER is one of tree_probe.py, or one of these treatment models
beside the correct outcome model: `iso_g` and `sig_g` (a logistic model calibrated by isotonic
regression or a sigmoid), `iso1_g` (isotonic, one calibrator).
"""

import os
import sys
import warnings
from multiprocessing import Pool
from pathlib import Path

import pandas as pd

OUT, CELL, N, DRAWS, JOBS = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
KINDS = ["true", *sys.argv[6:]]
sys.argv = ["tree_probe.py", os.devnull, CELL, "glm", str(N), "1", "1", "1"]
sys.path.insert(0, str(Path.cwd() / "tests" / "diagnostics" / "x341_uncounted_learners"))
import tree_probe as t
from sklearn.calibration import CalibratedClassifierCV

warnings.filterwarnings("ignore")
shipped = t.learners


def learners(kind):
    if kind in ("iso_g", "sig_g", "iso1_g"):
        q, g = shipped("glm")
        method = "sigmoid" if kind == "sig_g" else "isotonic"
        return q, CalibratedClassifierCV(g, method=method, cv=5, ensemble=kind != "iso1_g")
    return shipped(kind)


t.learners = learners


def one(r):
    frame, rows = t.s.draw(CELL, N, 10**6 * 777 + r), []
    for kind in KINDS:
        fit = t.fit(kind, frame, r)
        for e in ("ate", "atc", "att"):
            psi, scale = t.TRUTH[e]
            for strength in ("default", "measured"):
                shift = t.s.strength_of(strength) * scale
                row = {"draw": r, "learner": kind, "estimand": e, "strength": strength}
                row |= {"psi": fit[e].psi - psi, "se": fit[e].std_error}
                try:
                    b = t.s.package_limit(fit, e, strength, 0.95)
                    row |= {
                        "lower": b.lower - (psi - shift),
                        "upper": b.upper - (psi + shift),
                        "se_lower": abs(b.ci_lower - b.lower) / 1.6448536,
                        "se_upper": abs(b.ci_upper - b.upper) / 1.6448536,
                        "licensed": b.limit_reading.licensed,
                        "columns": fit.config.fitted_columns,
                        "nu2": b.nu2 if hasattr(b, "nu2") else float("nan"),
                    }
                    row["cov_lower"] = b.ci_lower <= psi - shift
                    row["cov_upper"] = b.ci_upper >= psi + shift
                except t.CapabilityError as error:
                    row["failed"] = str(error)[:60]
                rows.append(row)
    return rows


if __name__ == "__main__":
    with Pool(JOBS) as pool:
        out = [x for rows in pool.imap_unordered(one, range(DRAWS)) for x in rows]
    pd.DataFrame(out).to_csv(OUT, index=False, float_format="%.7g")
