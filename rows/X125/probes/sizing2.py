"""Rev 2 sizing: family-wise pass probability of the gated max-T cells, by replication count.

Planning values: FWER and power from the Gaussian oracle of the step-down max-T on the exact
correlation (`maxt.py`, numbers pasted below from its run), coverage 0.95 per calibration row.
Interval-calibration cells use an SE-ratio pass curve calibrated to the project's figures
(0.16 at R = 800, 0.80 at 1,600, 0.95 at 2,400; guide/studies.md "Sizing")."""
import sys
import numpy as np
from scipy.stats import beta, binom, norm
from scipy.optimize import brentq

def cp(k, R, conf=0.99):
    a = (1 - conf) / 2
    lo = np.where(k > 0, beta.ppf(a, k, R - k + 1), 0.0)
    hi = np.where(k < R, beta.ppf(1 - a, k + 1, R - k), 1.0)
    return lo, hi
def p_band(p, R, lo_b, hi_b):
    k = np.arange(R + 1); lo, hi = cp(k, R); return binom.pmf(k[(lo >= lo_b) & (hi <= hi_b)], R, p).sum()
def p_ceiling(p, R, c):
    k = np.arange(R + 1); _, hi = cp(k, R); return binom.pmf(k[hi <= c], R, p).sum()
def p_floor(p, R, f):
    k = np.arange(R + 1); lo, _ = cp(k, R); return binom.pmf(k[lo >= f], R, p).sum()
def p_below(p, R, c):
    k = np.arange(R + 1); _, hi = cp(k, R); return binom.pmf(k[hi < c], R, p).sum()
def p_above(p, R, c):
    k = np.arange(R + 1); lo, _ = cp(k, R); return binom.pmf(k[lo > c], R, p).sum()

# SE-ratio interval: sd of the ratio = kappa / sqrt(R), 99% half-width z * sd; pass when inside
# [0.93, 1.07] at a true ratio of 1. kappa fitted to 0.95 at R = 2,400.
Z = norm.ppf(0.995)
def p_se(R, kappa):
    s = kappa / np.sqrt(R); room = 0.07 - Z * s
    return 0.0 if room <= 0 else 2 * norm.cdf(room / s) - 1
KAPPA = brentq(lambda k: p_se(2400, k) - 0.95, 0.3, 3.0)

DELTA = 0.5
# (law, alpha) -> oracle max-T FWER; per law the oracle power of the rows with power >= 0.90
CALIBRATION = {  # complete-null gated laws: FWER -> alpha
    ("independent_null", 0.05): 0.0502, ("independent_null", 0.10): 0.1001,
    ("negative_pairs_null", 0.05): None, ("negative_pairs_null", 0.10): None,
}
CEILING = {}
POWER = {}

def family(R, coverage=0.95, configs=2):
    pr = {}
    for (law, a), f in CALIBRATION.items():
        pr[f"fwer_cal/{law}/{a}"] = p_band(f if f is not None else a, R, a * (1 - DELTA), a * (1 + DELTA))
    for (law, a), f in CEILING.items():
        pr[f"fwer_ceiling/{law}/{a}"] = p_ceiling(f, R, a * (1 + DELTA))
    for (law, row), pw in POWER.items():
        pr[f"power/{law}/{row}"] = p_floor(pw, R, 0.80)
    for cell in ("calibration/nulls_beside_signals/X1", "calibration/nulls_beside_signals/X5"):
        pr[cell] = p_se(R, KAPPA) * p_band(coverage, R, 0.92, 0.98)
    # controls: unadjusted and shrunken-SE FWER on the complete nulls (oracle 0.42-0.46, 0.22-0.24
    # under BH; max-T shrunken is similar), the shrunken-SE calibration control (coverage 0.88)
    for law in ("independent_null", "negative_pairs_null"):
        pr[f"ctrl_unadj/{law}"] = p_above(0.42, R, 0.075)
        pr[f"ctrl_shrunk/{law}"] = p_above(0.20, R, 0.075)
    for cell in ("X1", "X5"):
        pr[f"ctrl_cal_shrunk/{cell}"] = p_below(0.88, R, 0.92)
    return pr, np.prod(list(pr.values())) ** configs

if __name__ == "__main__":
    import json
    plan = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
    for k, v in plan.get("calibration", {}).items():
        law, a = k.split("|"); CALIBRATION[(law, float(a))] = v
    for k, v in plan.get("ceiling", {}).items():
        law, a = k.split("|"); CEILING[(law, float(a))] = v
    for k, v in plan.get("power", {}).items():
        law, row = k.split("|"); POWER[(law, row)] = v
    print(f"kappa {KAPPA:.3f}; SE-ratio pass at 1600/2400/3200/4000: "
          + " ".join(f"{p_se(R, KAPPA):.3f}" for R in (1600, 2400, 3200, 4000)))
    for cov in (0.95, 0.945, 0.955):
        line = []
        for R in range(1200, 4801, 400):
            pr, fam = family(R, cov); line.append(f"{R}:{fam:.3f}")
        print(f"coverage {cov} ({2 * len(pr)} gated cells):", " ".join(line))
    pr, fam = family(2800)
    print("worst at 2800:", sorted(((round(v, 4), k) for k, v in pr.items()))[:6])
