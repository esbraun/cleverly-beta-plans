"""Design review X46: predictive calibration family with the pilot's joint (correlated) errors.

Per probe set, resample the pilot samples jointly (so the D-LTMLE/D-SDR and I x2/x0.5 cells keep
their correlation), compute each cell's standardized bias and SE ratio, and average the product
of the cells' pass probabilities.  Sets are independent seed streams, so the family is the
product over sets.  tau = 0: X46 pools no arms; each cell has its own pilot.
c scales the SD of the SE-ratio estimate (1 = calibration_pass_probability; 1.0692 = the X40
review's fit to AGENT-BRIEF's 0.95 at R = 2,400).
"""

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests.studies import longitudinal_repeated_crossfit_properties as p  # noqa: E402
from tests.unit import test_longitudinal_repeated_crossfit_design as d  # noqa: E402
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability  # noqa: E402
from scipy.stats import norm  # noqa: E402

rows = pd.read_csv("/home/claude/cleverly-tmle/tests/diagnostics/x46_sizing/rows.csv.gz")
B = 2000
rng = np.random.default_rng(46)


def cal(bias, ratio, R, c):
    crit = float(norm.ppf(0.975)) * ratio
    cov = float(norm.cdf(crit - bias) - norm.cdf(-crit - bias))
    # se_noise chosen so that spread = c * ratio / sqrt(2(R-1))
    extra = (c**2 - 1.0) / (2.0 * (R - 1)) * R
    return calibration_pass_probability(
        R, true_se_ratio=ratio, coverage=cov, se_noise=float(np.sqrt(max(extra, 0.0)))
    )


cells = {}
for label, (fit_set, scenario, name) in p.CALIBRATION.items():
    cells[label] = (d.SETS[scenario], scenario, name)

by_set = {}
for label, (st, sc, nm) in cells.items():
    by_set.setdefault(st, []).append(label)

draws = {}
for st, labels in by_set.items():
    sub = rows[rows["set"] == st]
    reps = np.sort(sub["replicate"].unique())
    k = len(reps)
    mats = {}
    for label in labels:
        _, sc, nm = cells[label]
        g = sub[(sub["scenario"] == sc) & (sub["name"] == nm)].set_index("replicate").loc[reps]
        mats[label] = (g["psi_med"].to_numpy() - g["truth"].to_numpy(), g["se_med"].to_numpy())
    idx = rng.integers(0, k, size=(B, k))
    out = {}
    for label, (err, se) in mats.items():
        e = err[idx]
        s = se[idx]
        sd = e.std(axis=1, ddof=1)
        out[label] = (e.mean(axis=1) / sd, s.mean(axis=1) / sd, err.mean() / err.std(ddof=1), se.mean() / err.std(ddof=1))
    draws[st] = (k, out)
    if len(labels) > 1:
        r = np.corrcoef([out[l][1] for l in labels])
        print(st, "SE-ratio bootstrap correlation", labels, np.round(r, 3).tolist())

for label, (st, sc, nm) in cells.items():
    k, out = draws[st]
    b, r, b0, r0 = out[label]
    print(f"{label:18s} k={k} bias={b0:+.4f} ratio={r0:.4f} boot_sd_ratio={r.std():.4f} analytic={r0/np.sqrt(2*(k-1)):.4f}")


def family(Rmap, c):
    total = 1.0
    per = {}
    for st, labels in by_set.items():
        k, out = draws[st]
        prod = np.ones(B)
        for label in labels:
            R = Rmap(label)
            b, r, _, _ = out[label]
            vals = np.array([cal(abs(bb), rr, R, c) for bb, rr in zip(b, r)])
            per[label] = vals.mean()
            prod *= vals
        total *= prod.mean()
    return total, per


for c in (1.0, 1.0692):
    print(f"\n== c = {c}")
    for R in (6000, 8000, 10000, 12000, 16000, 24000):
        tot, per = family(lambda label: R, c)
        indep = float(np.prod(list(per.values())))
        print(f"R={R:6d} joint-predictive family={tot:.4f} independent-product={indep:.4f} "
              + " ".join(f"{k}={v:.3f}" for k, v in per.items()))
