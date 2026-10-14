"""X46 rev 2 sizing rule (M2): X19's declared projection applied to X46's replication counts.

projected(bias, mcse, se_ratio, n0 -> n): standardized bias (|b| + mcse) * sqrt(n0 / n);
SE-ratio deficit (1 - min(r, 1)) * n0 / n.  Primary rows need bias pass >= 0.95 at 1,600
replications; calibration cells need pass >= 0.90 each at 3,600 (X19
test_longitudinal_incremental_design.py, branch claude/project-thread-790g2z @ e288b730).
Usage: rule.py  (prints the smallest multiple of 4,000 meeting both, from each reading)
"""
import sys
import numpy as np
from scipy.stats import norm, t as student
sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability  # noqa: E402

PRIMARY_R, CAL_R = 1_600, 3_600


def projected(b, mcse, r, n0, n):
    return (abs(b) + mcse) * np.sqrt(n0 / n), 1.0 - (1.0 - min(r, 1.0)) * n0 / n


def bias_pass(b, reps):
    half = float(student.ppf(0.995, reps - 1)); spread = 1 / np.sqrt(reps)
    room = 0.25 - half * spread
    return float(norm.cdf((room - b) / spread) - norm.cdf((-room - b) / spread))


def cal_pass(b, r, reps):
    crit = float(norm.ppf(0.975)) * r
    cov = float(norm.cdf(crit - b) - norm.cdf(-crit - b))
    return calibration_pass_probability(reps, true_se_ratio=r, coverage=cov)


def size(rows, step=4_000, top=200_000):
    """rows: (label, role, bias, mcse, se_ratio, n0); role primary or calibration."""
    for n in range(step, top + 1, step):
        ok = True
        for label, role, b, m, r, n0 in rows:
            pb, pr = projected(b, m, r, n0, n)
            p = bias_pass(pb, PRIMARY_R) if role == "primary" else cal_pass(pb, pr, CAL_R)
            ok &= p >= (0.95 if role == "primary" else 0.90)
        if ok:
            return n
    return None


def report(rows, n):
    for label, role, b, m, r, n0 in rows:
        pb, pr = projected(b, m, r, n0, n)
        p = bias_pass(pb, PRIMARY_R) if role == "primary" else cal_pass(pb, pr, CAL_R)
        print(f"   {label} [{role}] at n={n}: bias {pb:.3f} se_ratio {pr:.4f} pass {p:.3f}")


if __name__ == "__main__":
    # X19 sizing reading at n = 8,000 (reading.csv, five folds, law A), 600 draws.
    x19 = [
        ("x0.5 contrast", "primary", -0.253267, 0.0408248, 0.97297, 8000),
        ("x2 contrast", "primary", 0.266441, 0.0408248, 0.947092, 8000),
        ("x2 level", "primary", 0.135746, 0.0408248, 0.986138, 8000),
        ("x0.5 contrast", "calibration", -0.253267, 0.0408248, 0.97297, 8000),
        ("x2 contrast", "calibration", 0.266441, 0.0408248, 0.947092, 8000),
    ]
    n = size(x19)
    print("from X19's 8,000 reading:", n)
    report(x19, n)
    for m in (24_000, 48_000):
        print("check", m); report(x19, m)
