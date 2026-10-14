"""X46 rev 2 sizing rule (M2), applied to the rev 2 pilots.

The rule is X19's declared projection (tests/unit/test_longitudinal_incremental_design.py on
claude/project-thread-790g2z @ e288b730): from a pilot reading at n0, the standardized bias at n is
(|b| + mcse) * sqrt(n0 / n), and an SE-ratio deficit (1 - min(r, 1)) shrinks as n0 / n; a ratio
above one is not projected.  X46's thresholds: every gated primary row passes its bias rule
(99% Student interval inside 0.25 SD) with probability >= 0.95 at 1,600 replications, and every
calibration cell passes the interval_calibration rule with probability >= 0.90 at 3,600.

Readings: single-draw pilots (pilot.py, rows psi/se) and the draw 0 and median rows of the
repeat emulation (pilot3.py).  Readings at one n are pooled by replication count.
Usage: rule2.py
"""
import glob
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm, t as student

sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/rem")
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability  # noqa: E402
import pilot  # noqa: E402

HERE = "/home/claude/cleverly-beta-plans/_x46/rem"
PRIMARY_R, CAL_R = 1_600, 3_600


def bias_pass(b, reps):
    half = float(student.ppf(0.995, reps - 1)); spread = 1 / np.sqrt(reps)
    room = 0.25 - half * spread
    return float(norm.cdf((room - b) / spread) - norm.cdf((-room - b) / spread))


def cal_pass(b, r, reps):
    crit = float(norm.ppf(0.975)) * r
    cov = float(norm.cdf(crit - b) - norm.cdf(-crit - b))
    return calibration_pass_probability(reps, true_se_ratio=r, coverage=cov)


def projected(b, m, r, n0, n):
    return (abs(b) + m) * np.sqrt(n0 / n), 1.0 - (1.0 - min(r, 1.0)) * n0 / n


def readings(which, n, kind):
    """Per-name (bias/sd, se_ratio, reps) from the pilot files at n; kind 'draw' or 'median'."""
    out = {}
    files = []
    if kind == "draw":
        files += [(f, "psi", "se") for f in glob.glob(f"{HERE}/pilot_{which}_{n}.csv")]
        files += [(f, "psi0", "se0") for f in glob.glob(f"{HERE}/pilot3_{which}_{n}.csv")]
    else:
        files += [(f, "psi_med", "se_med") for f in glob.glob(f"{HERE}/pilot3_{which}_{n}.csv")]
    for f, p, s in files:
        d = pd.read_csv(f, float_precision="round_trip")
        for name, part in d.groupby("name", sort=False):
            truth = pilot.truth_of(which, name)
            est, se = part[p].to_numpy(), part[s].to_numpy()
            sd = est.std(ddof=1)
            out.setdefault(name, []).append(((est.mean() - truth) / sd, se.mean() / sd, len(est)))
    pooled = {}
    for name, parts in out.items():
        reps = sum(k for _, _, k in parts)
        b = sum(x * k for x, _, k in parts) / reps
        r = sum(x * k for _, x, k in parts) / reps
        pooled[name] = (b, 1 / np.sqrt(reps), r, reps)
    return pooled


def size(rows, grid):
    for n in grid:
        if all(
            (bias_pass(projected(b, m, r, n0, n)[0], PRIMARY_R) >= 0.95) if role == "primary"
            else (cal_pass(*projected(b, m, r, n0, n), CAL_R) >= 0.90)
            for _, role, b, m, r, n0 in rows
        ):
            return n
    return None


def report(rows, n):
    fam = 1.0
    for label, role, b, m, r, n0 in rows:
        pb, pr = projected(b, m, r, n0, n)
        p = bias_pass(pb, PRIMARY_R) if role == "primary" else cal_pass(pb, pr, CAL_R)
        if role == "calibration":
            fam *= p
        print(f"    {label:48s} [{role[:3]}] n0={n0} bias {b:+.3f} r {r:.3f} -> at {n}: bias {pb:.3f} "
              f"r {pr:.4f} pass {p:.3f}")
    return fam


if __name__ == "__main__":
    plan = {
        # law: (base n, gated primary names, calibration names)
        "DL": None, "DS": None, "M": None, "S": None, "C": None, "I": None,
    }
    for which in ("DL", "DS", "M", "S", "C", "I"):
        for n in sorted({int(os.path.basename(f).split("_")[-1][:-4]) for f in glob.glob(f"{HERE}/pilot*_{which}_*.csv")}):
            for kind in ("draw", "median"):
                rd = readings(which, n, kind)
                if not rd:
                    continue
                print(f"law {which} n {n} [{kind}]")
                for name, (b, m, r, reps) in rd.items():
                    pr = bias_pass(abs(b) + m, PRIMARY_R)
                    pc = cal_pass(abs(b) + m, min(r, 1.0) if r < 1 else r, CAL_R)
                    print(f"    {name:48s} reps {reps:5d} bias {b:+.3f} (mcse {m:.3f}) se_ratio {r:.3f} "
                          f"| at this n: primary pass {pr:.3f} calibration pass {pc:.3f}")
