"""X46 rev 2 sizing decision (M2, m2, m3) from the repeat-emulation pilots (pilot3.py).

The readings are the X46 estimator itself: the median of three draws with the (3.14) variance,
computed by the shipped median_estimates on per-draw fits.  For each law and piloted n:

* primary rows: X19's bias rule, standardized bias + 1 MC SE, pass >= 0.95 at 1,600 replications;
* calibration cells: interval_calibration pass >= 0.90 at 3,600 replications, at the measured
  SE ratio (no projection: the reading is at the size it sizes);
* family: the product of the calibration cells' pass probabilities (independence; the D cells
  are positively correlated, which raises the true family probability);
* band cells: joint coverage of psi_med +- c * se_med with c the 95% max-|z| quantile of a
  Gaussian with the pilot's correlation of the z statistics, its gate pass probability at 3,600
  (99% Clopper-Pearson inside [0.92, 0.98]), and the pointwise control's joint coverage.

Usage: rule3.py
"""
import sys

import numpy as np
import pandas as pd
from scipy.stats import beta, binom

sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/rem")
import pilot  # noqa: E402
from rule2 import CAL_R, PRIMARY_R, bias_pass, cal_pass  # noqa: E402

HERE = "/home/claude/cleverly-beta-plans/_x46/rem"
FILES = {
    # law: {n: [pilot3 files]} -- law D and M read only the g_bounds=(0.01, 1) runs.
    "DL": {2000: ["pilot3_g01_DL_2000.csv.gz"], 8000: ["pilot3_g01_DL_8000.csv.gz", "pilot3_g01b_DL_8000.csv.gz"]},
    "DS": {2000: ["pilot3_g01_DS_2000.csv.gz"], 8000: ["pilot3_g01_DS_8000.csv.gz", "pilot3_g01b_DL_8000.csv.gz"]},  # SDR = LTMLE to 3 decimals with cell means (pilot3_g01_D*_8000.log); DL b set stands in
    "M": {2000: ["pilot3_g01_M_2000.csv.gz"], 8000: ["pilot3_g01_M_8000.csv.gz", "pilot3_g01b_M_8000.csv.gz"]},
    "S": {2000: ["pilot3_S_2000.csv.gz"], 8000: ["pilot3_g01_S_8000.csv.gz", "pilot3_g01b_S_8000.csv.gz"]},
    "C": {2000: ["pilot3_C_2000.csv.gz"], 8000: ["pilot3_C_8000.csv.gz", "pilot3_g01b_C_8000.csv.gz"]},
    "I": {40000: ["pilot3_I_40000.csv.gz", "pilot3as_I_40000.csv.gz"]},
}
CALIBRATION = {
    "DL": ["ate_regimen[always vs never]", "ate_regimen[treat_if_l2 vs never]"],
    "DS": ["ate_regimen[always vs never]", "ate_regimen[treat_if_l2 vs never]"],
    "M": ["msm_regimen[duration]"],
    "S": ["ate_regimen[always vs never @ t=3]"],
    "C": ["ate_regimen[always vs never]"],
    "I": ["ate_regimen[odds x2 vs natural course]", "ate_regimen[odds x0.5 vs natural course]"],
}


def band_pass(p, reps=CAL_R):
    k = np.arange(reps + 1)
    lo = np.where(k > 0, beta.ppf(0.005, k, reps - k + 1), 0.0)
    hi = np.where(k < reps, beta.ppf(0.995, k + 1, reps - k), 1.0)
    ok = (lo >= 0.92) & (hi <= 0.98)
    return float(binom.pmf(k[ok], reps, p).sum())


def load(which, files):
    frames = []
    for f in files:
        try:
            frames.append(pd.read_csv(f"{HERE}/{f}", float_precision="round_trip"))
        except FileNotFoundError:
            return None
    return pd.concat(frames, ignore_index=True)


def main():
    rng = np.random.default_rng(46)
    for which, sizes in FILES.items():
        for n, files in sizes.items():
            d = load(which, files)
            if d is None:
                print(f"law {which} n {n}: no reading yet")
                continue
            fam, worst_primary = 1.0, 1.0
            print(f"law {which} n {n} ({d.seed.nunique()} samples)")
            zs = {}
            for name, part in d.groupby("name", sort=False):
                truth = pilot.truth_of(which, name)
                est, se = part.psi_med.to_numpy(), part.se_med.to_numpy()
                sd = est.std(ddof=1)
                b, m, r = (est.mean() - truth) / sd, 1 / np.sqrt(len(est)), se.mean() / sd
                pp = bias_pass(abs(b) + m, PRIMARY_R)
                worst_primary = min(worst_primary, pp)
                line = f"    {name:46s} bias {b:+.3f} se_ratio {r:.3f} primary {pp:.3f}"
                if name in CALIBRATION[which]:
                    pc = cal_pass(abs(b) + m, r, CAL_R)
                    fam *= pc
                    line += f" calibration {pc:.3f}"
                print(line)
                zs[name] = pd.Series((est - truth) / se, index=part.seed.to_numpy())
            z = pd.DataFrame(zs).dropna().to_numpy()
            corr = np.corrcoef(z.T)
            sim = np.abs(rng.multivariate_normal(np.zeros(len(corr)), corr, size=200_000)).max(axis=1)
            c = float(np.quantile(sim, 0.95))
            joint = float(np.mean(np.abs(z).max(axis=1) <= c))
            pointwise = float(np.mean(np.abs(z).max(axis=1) <= 1.959964))
            print(f"    worst primary pass {worst_primary:.3f}; calibration family pass {fam:.3f}; band over "
                  f"{z.shape[1]} names: c {c:.3f} joint coverage {joint:.3f} (mcse {np.sqrt(joint*(1-joint)/len(z)):.3f}) "
                  f"band pass at {CAL_R} {band_pass(joint):.3f}; pointwise joint {pointwise:.3f} "
                  f"control fails with prob {1 - band_pass(pointwise):.3f}")


if __name__ == "__main__":
    main()
