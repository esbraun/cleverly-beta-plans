"""Fix-18 Stage 0: the registered longitudinal classifier-route draws of mtp-density-tails.

usage: python stage0.py   (from cleverly-tmle at e735eed9 or later, with its .venv)
Reads tests/canonical/mtp_density_tails/property-replicates.parquet and prints, per longitudinal
cell, the SE ratio against the plain, MAD and IQR spreads, kurtosis, skew, misses on each side,
then the empirical and curve-implied correlation of each plan mean with the natural mean."""
import numpy as np
import pandas as pd
from scipy import stats

r = pd.read_parquet("tests/canonical/mtp_density_tails/property-replicates.parquet")
rows = []
m = r[r.cell.str.match(r"(LTMLE|SDR)_(ate|ey)_.*__(reported|correctly_specified)$")]
for cell, g in m.groupby("cell"):
    e, se, t = g.estimate.to_numpy(), g.std_error.to_numpy(), g.truth.iloc[0]
    sd = e.std(ddof=1)
    mad = 1.4826 * np.median(np.abs(e - np.median(e)))
    iqr = (np.quantile(e, 0.75) - np.quantile(e, 0.25)) / 1.349
    z = (e - t) / se
    rows.append(dict(cell=cell, R=len(e), se_ratio=se.mean() / sd, ratio_mad=se.mean() / mad,
                     ratio_iqr=se.mean() / iqr, kurt=stats.kurtosis(e), skew=stats.skew(e),
                     cov=(np.abs(z) < 1.96).mean(), lo=(z < -1.96).mean(), hi=(z > 1.96).mean()))
print(pd.DataFrame(rows).round(3).to_string())


def cell(est, lbl):
    name = [c for c in r.cell.unique() if c.startswith(f"{est}_{lbl}__")
            and ("reported" in c or "correctly" in c)][0]
    return r[r.cell == name].set_index("replicate")[["estimate", "std_error"]]


for est in ("LTMLE", "SDR"):
    for pol in ("scale_at_2", "up", "up_then_history"):
        s, n, a = cell(est, f"ey_{pol}"), cell(est, "ey_natural"), cell(est, f"ate_{pol}_vs_natural")
        j = s.join(n, lsuffix="_s", rsuffix="_n").join(a)
        ic_cov = ((j.std_error_s**2 + j.std_error_n**2 - j.std_error**2) / 2).mean()
        ic_corr = ic_cov / np.sqrt((j.std_error_s**2).mean() * (j.std_error_n**2).mean())
        print(est, pol, "empirical corr %.3f, curve corr %.3f" % (
            np.corrcoef(j.estimate_s, j.estimate_n)[0, 1], ic_corr))
