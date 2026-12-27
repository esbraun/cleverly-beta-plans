"""Fits that T12 labels through the pair (3 columns on 40 or more clusters) on laws no study holds.

Run from the repository root:  PYTHONPATH=. python t12_other_laws.py CASE DRAWS [FIRST_SEED]
Each draw repeats its treatment and sizes until T12's effective count holds, as the study does.
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.special import expit

from tests.studies import _design_width_clusters_law as law

NODES, WEIGHTS = np.polynomial.hermite_e.hermegauss(60)
WEIGHTS = WEIGHTS / WEIGHTS.sum()


def unequal(rng, informative):
    """52 clusters of 8 to 40 rows, shares U(.3, .7); the risk may follow the size."""
    sizes = rng.integers(8, 41, 52)
    codes = np.repeat(np.arange(52), sizes)
    a = (rng.random(codes.size) < rng.uniform(0.3, 0.7, 52)[codes]).astype(int)
    shift = 0.2 * (sizes - 24) / 16 if informative else 0.0
    zero, one = rng.uniform(0.2, 0.6, 52) + shift, rng.uniform(0.3, 0.7, 52) + shift
    support = np.arange(8, 41)
    extra = 0.2 * (support * (support - 24) / 16).sum() / support.sum() if informative else 0.0
    return codes, a, rng.normal(size=(52, 2)), zero, one, (0.4 + extra, 0.5 + extra)


def confounded(rng, rows):
    """44 equal clusters; both cluster covariates move the shares and the risks, logistic models."""
    codes = np.repeat(np.arange(44), rows)
    w = rng.normal(size=(44, 2))
    a = (rng.random(codes.size) < expit(0.3 * w[:, 0] - 0.2 * w[:, 1])[codes]).astype(int)
    index = -0.4 + 0.6 * w[:, 0] + 0.5 * w[:, 1]
    risks = []
    for effect in (0.0, 0.4):
        mean = expit(index + effect)
        risks.append(rng.beta(8 * mean, 8 * (1 - mean)))
    spread = np.hypot(0.6, 0.5)
    truth = [float(WEIGHTS @ expit(-0.4 + e + spread * NODES)) for e in (0.0, 0.4)]
    return codes, a, w, *risks, tuple(truth)


CASES = {
    "unequal": lambda rng: unequal(rng, False),
    "unequal_informative": lambda rng: unequal(rng, True),
    "confounded": lambda rng: confounded(rng, 200),
}
name, draws = sys.argv[1], int(sys.argv[2])
first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
design = law.EDGE["j50"]  # only the learners and the two covariate names are read from it
rows = []
for seed in range(first, first + draws):
    rng = np.random.default_rng(34_270_000 + seed)
    while True:
        codes, a, w, zero, one, (m0, m1) = CASES[name](rng)
        if law.qualifies(a, codes):
            break
    frame = pd.DataFrame(w[codes], columns=["W0", "W1"])
    frame["A"], frame["cluster"] = a, codes
    risk = np.where(a == 1, one[codes], zero[codes])
    frame["Y"] = (rng.random(codes.size) < risk).astype(float)
    truth = {"ey0": m0, "ey1": m1, "ate": m1 - m0, "rr": m1 / m0,
             "or": m1 / (1 - m1) / (m0 / (1 - m0))}
    result = law.fit(design, frame)
    for target in law.TARGETS:
        item, true = result[target], truth[target]
        log = target in law.RATIOS
        error = item.log_psi - np.log(true) if log else item.psi - true
        rows.append((target, error, item.std_error, item.ci[0] <= true <= item.ci[1],
                     item.support.label == "supported" and item.support.row == "T12"))
table = pd.DataFrame(rows, columns=["target", "error", "se", "covered", "ok"])
out = {"case": name, "draws": draws}
for target, part in table.groupby("target", sort=False):
    out[target] = {"coverage": round(part["covered"].mean(), 4),
                   "se_ratio": round(part["se"].mean() / part["error"].std(ddof=1), 4),
                   "bias_sd": round(part["error"].mean() / part["error"].std(ddof=1), 3),
                   "supported": round(part["ok"].mean(), 4)}
print(json.dumps(out))
