"""Fix-18 Stage 1a: decompose each registered estimate into its first-order term and remainder.

usage (from cleverly-tmle): python decompose.py STAGE1A_DIR
psi_hat - psi0 = P_n D0 + R_n, with D0 the exact EIF (eif_*.csv). Per cell: the variance shares
of P_n D0 and R_n and twice their covariance, the mean remainder in empirical SDs, the SE ratio,
n SE^2 over the row variance of D0 (median), and the efficiency-bound ratio n Var(psi_hat) / SD0^2."""
import sys
import numpy as np
import pandas as pd

d = sys.argv[1]
tails = pd.read_parquet("tests/canonical/mtp_density_tails/property-replicates.parquet")
lmtp = pd.read_parquet("tests/canonical/longitudinal_mtp/property-replicates.parquet")
from tests.studies import longitudinal_mtp_common as c

cases = []
for est in ("LTMLE", "SDR"):
    z = pd.concat([pd.read_csv(f"{d}/eif_{est}_{lo}.csv") for lo in (0, 1600)]).set_index("replicate")
    for pol, cell in (("scale at 2", f"{est}_ate_scale_at_2_vs_natural__reported"),
                      ("up", f"{est}_ate_up_vs_natural__correctly_specified")):
        cases.append((f"default {est} {pol}", tails[tails.cell == cell], z, pol))
z = pd.read_csv(f"{d}/eif_classifier_route.csv").set_index("replicate")
cases.append(("oracle classifier LTMLE up (longitudinal-mtp)",
              lmtp[lmtp.cell == "classifier_route__correctly_specified"], z, "up"))
out = []
for name, g, z, pol in cases:
    g = g.set_index("replicate").join(z, how="inner")
    n, t = 2000, g.truth.iloc[0]
    pn = g[f"pn_c_{pol}"]
    rn = g.estimate - t - pn
    V = g.estimate.var()
    out.append({"case": name, "R": len(g),
                "var_PnD0/V": pn.var() / V, "var_Rn/V": rn.var() / V,
                "2cov/V": 2 * np.cov(pn, rn)[0, 1] / V,
                "mean_Rn/SD": rn.mean() / np.sqrt(V),
                "se_ratio": g.std_error.mean() / np.sqrt(V),
                "med_nSE2/varD0": (n * g.std_error**2 / g[f"var_c_{pol}"]).median(),
                "nV/SD0^2": n * V / c.continuous_contrast_sd(pol) ** 2,
                "coverage": ((g.estimate - t).abs() <= 1.959964 * g.std_error).mean()})
pd.set_option("display.width", 200)
print(pd.DataFrame(out).round(3).to_string(index=False))
