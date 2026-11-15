"""LTMLE and SDR calibration pilots: bias, SE ratio, coverage by side and estimand, z tails."""
import sys, math; sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np, pandas as pd
from scipy import stats
from tests.studies import mtp_density_tails_pilot as pilot, mtp_density_tails_fits as fits
rows = pd.read_csv(pilot.OUTPUT)
Z = stats.norm.ppf(0.975)
for label in ("calibration_LTMLE", "calibration_SDR"):
    print(f"== {label}")
    for est in fits.LONGITUDINAL_ESTIMANDS:
        r = rows[(rows.label == label) & (rows.reading == est)]
        t = fits.LONGITUDINAL_TRUTH[est]
        e, s = r.estimate.to_numpy(), r.std_error.to_numpy()
        z = (e - t) / s
        cov = np.mean(np.abs(z) <= Z)
        lo, hi = np.mean(z < -Z), np.mean(z > Z)
        bias_sd = (e.mean() - t) / e.std(ddof=1)
        print(f"{est:34s} n={len(r)} bias/SD={bias_sd:+.3f} (MC SE {1/math.sqrt(len(r)):.3f}) SEratio={s.mean()/e.std(ddof=1):.3f} cov={cov:.3f} miss low {lo:.3f} high {hi:.3f} "
              f"z mean {z.mean():+.3f} sd {z.std(ddof=1):.3f} skew {stats.skew(z):+.2f} kurt {stats.kurtosis(z):+.2f} "
              f"cov(oracle-SD) {np.mean(np.abs(e-t) <= Z*e.std(ddof=1)):.3f}")
# How likely is 0.927 at true 0.95 over 400 draws?
print("P(cov <= 0.927 | 0.95, 400) =", stats.binom.cdf(round(0.927*400), 400, 0.95))
print("LTMLE corr of SE with |error|:", end=" ")
r = rows[(rows.label == "calibration_LTMLE") & (rows.reading == fits.LONGITUDINAL_GATED)]
t = fits.LONGITUDINAL_TRUTH[fits.LONGITUDINAL_GATED]
print(round(np.corrcoef(r.std_error, np.abs(r.estimate - t))[0, 1], 3), "; SE cv", round(r.std_error.std()/r.std_error.mean(), 3))
